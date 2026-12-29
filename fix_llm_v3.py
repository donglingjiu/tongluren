# -*- coding: utf-8 -*-
"""llm_client v3：v1 全接口保留（..config / extract_json / embed / chat完整签名）+ 模型池故障切换"""
import io, shutil

P = r'C:\Users\ghfan\tongluren\backend\app\services\llm_client.py'
shutil.copy(P, P + '.bak_v2')   # v2 留档；v1 已有 .bak_v1
V3 = '''# -*- coding: utf-8 -*-
"""LLM 客户端 v3：多模型池 + 故障自动切换 + 冷却记忆（v1 全接口保留）"""
import httpx, re, json, asyncio, time
from ..config import settings

_DEFAULT_POOL = ["glm-4.7-flash", "glm-5.3-flash", "glm-5.3", "glm-4.5-flash", "glm-4.5"]

class LLMFail(Exception):
    def __init__(self, msg, is_429=False):
        super().__init__(msg)
        self.is_429 = is_429

class LLMClient:
    """OpenAI 兼容协议客户端（智谱GLM/DeepSeek/通义通用），全异步，唯一 LLM 出入口
    v3: 同 key 免费模型池——429/5xx/网络错/空回复 自动切换下一个模型，冷却记忆"""

    def __init__(self):
        self._cd = {}        # model -> 冷却到期时间戳
        self._fc = {}        # model -> 连续失败次数
        self._last_ok = None # 粘性：最近成功的模型优先复用

    def _pool(self):
        raw = getattr(settings, "llm_models", "") or ""
        pool = [m.strip() for m in raw.split(",") if m.strip()]
        if settings.llm_model and settings.llm_model not in pool:
            pool.insert(0, settings.llm_model)
        return pool or list(_DEFAULT_POOL)

    def _pick(self):
        now = time.time()
        alive = [m for m in self._pool() if self._cd.get(m, 0) <= now]
        if alive:
            return self._last_ok if self._last_ok in alive else alive[0]
        return min(self._pool(), key=lambda m: self._cd.get(m, 0))  # 全冷却→最快到期强搏

    def _mark_fail(self, m, is_429):
        self._fc[m] = self._fc.get(m, 0) + 1
        cd = 90 if is_429 else 60
        if self._fc[m] >= 3:
            cd = 300
        self._cd[m] = time.time() + cd

    def _mark_ok(self, m):
        self._fc[m] = 0
        self._cd[m] = 0
        self._last_ok = m

    def status(self):
        now = time.time()
        return {"current": self._last_ok or self._pick(), "pool": self._pool(),
                "cooldown_s": {m: max(0, int(self._cd.get(m, 0) - now))
                               for m in self._pool() if self._cd.get(m, 0) > now},
                "fails": dict(self._fc)}

    async def _call(self, model, messages, temperature):
        body = {"model": model, "messages": messages, "temperature": temperature}
        headers = {"Authorization": f"Bearer {settings.llm_api_key}",
                   "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=settings.llm_timeout) as cli:
            r = await cli.post(f"{settings.llm_base_url}/chat/completions",
                               headers=headers, json=body)
            if r.status_code in (429, 500, 502, 503):
                raise LLMFail(f"{model}: HTTP {r.status_code}", is_429=(r.status_code == 429))
            r.raise_for_status()
            content = r.json()["choices"][0]["message"]["content"]
            if not (content and content.strip()):
                raise LLMFail(f"{model}: empty/blank content", is_429=False)
            return content

    async def chat(self, messages: list[dict], temperature: float = 0.85, json_mode: bool = False) -> str:
        # json_mode 与 v1 一致：flash 系 response_format 不稳，靠提示词+extract_json 兜底，此参数仅保留签名兼容
        last = None
        for _ in range(len(self._pool()) + 2):
            m = self._pick()
            try:
                txt = await self._call(m, messages, temperature)
                self._mark_ok(m)
                return txt
            except LLMFail as e:
                self._mark_fail(m, e.is_429)
                last = str(e)
                print(f"[llm] {last} -> 切换下一个模型")
            except httpx.RequestError as e:
                self._mark_fail(m, False)
                last = f"{m}: 无法连接 {type(e).__name__}"
                print(f"[llm] {last} -> 切换下一个模型")
        raise RuntimeError(f"LLM模型池全部不可用: {last}")

    async def probe(self):
        try:
            await self.chat([{"role": "user", "content": "hi"}], temperature=0.1)
            return {"ok": True, "model": self._last_ok}
        except Exception as e:
            return {"ok": False, "error": str(e)[:120]}

    async def embed(self, texts: list[str]) -> list[list[float]] | None:
        """v1 原样保留：memory_service 向量检索依赖"""
        if not settings.emb_key:
            return None
        try:
            async with httpx.AsyncClient(timeout=30) as cli:
                r = await cli.post(f"{settings.emb_base_url}/embeddings",
                    headers={"Authorization": f"Bearer {settings.emb_key}"},
                    json={"model": settings.embedding_model, "input": texts})
                r.raise_for_status()
                return [d["embedding"] for d in r.json()["data"]]
        except Exception as e:
            print(f"[llm] embed failed: {e}")
            return None

def extract_json(text: str) -> dict:
    """模块级函数：style_service 等以 from .llm_client import extract_json 消费"""
    m = re.search(r"\\{.*\\}", text, re.S)
    return json.loads(m.group(0)) if m else {}

llm = LLMClient()
'''
io.open(P, 'w', encoding='utf-8', newline='').write(V3)
print('[OK] v3 落盘（v2 已备份 .bak_v2）')
