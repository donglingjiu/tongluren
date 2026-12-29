# -*- coding: utf-8 -*-
"""LLM 模型池+自动切换：config 池字段 / llm_client v2 重写 / api status+ping 路由"""
import io, re, shutil, os

B = r'C:\Users\ghfan\tongluren\backend\app'

# ── 针1：config.py 加 llm_models 字段 ──
P1 = os.path.join(B, 'config.py')
t1 = io.open(P1, encoding='utf-8').read()
if 'llm_models' in t1:
    print('[SKIP] 针1：llm_models 已存在')
else:
    m = re.search(r'(\n\s*llm_model\s*:\s*str[^\n]*)', t1)
    if m:
        ADD = ('\n    llm_models: str = ""  # 备选模型池（逗号分隔）；留空则仅用 llm_model'
               '\n        # 免费池参考: glm-4.7-flash,glm-5.3-flash,glm-5.3,glm-4.5-flash,glm-4.5')
        t1 = t1[:m.end()] + ADD + t1[m.end():]
        io.open(P1, 'w', encoding='utf-8', newline='').write(t1)
        print('[OK] 针1：config.py 加 llm_models 字段')
    else:
        print('[SKIP] 针1：llm_model 字段锚点未命中——对照侦察输出手工插')

# ── 针2：llm_client.py 整体重写为 v2（接口 await chat(msgs) 不变）──
P2 = os.path.join(B, 'services', 'llm_client.py')
t2 = io.open(P2, encoding='utf-8').read()
if 'class LLMClient' in t2 and '_pick' in t2:
    print('[SKIP] 针2：v2 已存在')
elif 'async def chat' in t2:
    shutil.copy(P2, P2 + '.bak_v1')
    V2 = '''# -*- coding: utf-8 -*-
"""LLM 客户端 v2：多模型池 + 故障自动切换 + 冷却记忆（接口不变：await chat(msgs)）"""
import time
import httpx
from .config import settings

_DEFAULT_POOL = ["glm-4.7-flash", "glm-5.3-flash", "glm-5.3", "glm-4.5-flash", "glm-4.5"]

class LLM429(Exception):
    pass

class LLMClient:
    def __init__(self):
        self._cd = {}        # model -> 冷却到期时间戳
        self._fc = {}        # model -> 连续失败次数
        self._last_ok = None # 粘性：最近成功的模型优先复用

    def _pool(self):
        raw = getattr(settings, "llm_models", "") or ""
        pool = [m.strip() for m in raw.split(",") if m.strip()]
        if getattr(settings, "llm_model", "") and settings.llm_model not in pool:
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

    async def _call(self, model, msgs):
        url = settings.llm_base_url.rstrip("/") + "/chat/completions"
        payload = {"model": model, "messages": msgs, "max_tokens": 300}
        headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
        to = getattr(settings, "llm_timeout", 30)
        async with httpx.AsyncClient(timeout=to) as c:
            r = await c.post(url, json=payload, headers=headers)
            if r.status_code == 429:
                raise LLM429(f"{model} 429")
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]

    async def probe(self):
        try:
            await self._call(self._pick(), [{"role": "user", "content": "hi"}])
            return {"ok": True, "model": self._last_ok}
        except Exception as e:
            return {"ok": False, "error": str(e)[:120]}

    async def chat(self, msgs):
        pool = self._pool()
        last_err = None
        tried = 0
        while tried < len(pool) + 2:
            m = self._pick()
            tried += 1
            try:
                txt = await self._call(m, msgs)
                self._mark_ok(m)
                return txt
            except LLM429:
                self._mark_fail(m, True); last_err = f"{m}: 429"
            except Exception as e:
                self._mark_fail(m, False); last_err = f"{m}: {str(e)[:80]}"
        raise RuntimeError(f"模型池全部不可用——{last_err}")

llm = LLMClient()
'''
    io.open(P2, 'w', encoding='utf-8', newline='').write(V2)
    print('[OK] 针2：llm_client.py 重写为 v2（原文件备份 .bak_v1）')
else:
    print('[SKIP] 针2：未找到 async def chat——结构异常，请贴侦察输出')

# ── 针3：api.py 加 /llm/status + /llm/ping 路由 ──
P3 = os.path.join(B, 'api.py')
t3 = io.open(P3, encoding='utf-8').read()
if '/llm/status' in t3:
    print('[SKIP] 针3：路由已存在')
else:
    m = re.search(r'@router\.post\("/conversations/\{conv_id\}/messages"\)', t3)
    if m:
        LLM_RT = '''

@router.get("/llm/status")
def llm_status(user: User = Depends(get_current_user)):
    from .services.llm_client import llm
    return llm.status()

@router.post("/llm/ping")
async def llm_ping(user: User = Depends(get_current_user)):
    from .services.llm_client import llm
    return await llm.probe()

'''
        t3 = t3[:m.start()] + LLM_RT + t3[m.start():]
        io.open(P3, 'w', encoding='utf-8', newline='').write(t3)
        print('[OK] 针3：/api/llm/status + /api/llm/ping 已插入')
    else:
        print('[SKIP] 针3：POST messages 锚点未命中')

# ── 针4：.env 写入默认池 ──
P4 = r'C:\Users\ghfan\tongluren\backend\.env'
if os.path.exists(P4):
    t4 = io.open(P4, encoding='utf-8').read()
    if 'LLM_MODELS' not in t4:
        io.open(P4, 'a', encoding='utf-8').write(
            '\nLLM_MODELS=glm-4.7-flash,glm-5.3-flash,glm-5.3,glm-4.5-flash,glm-4.5\n')
        print('[OK] 针4：.env 写入默认免费模型池')
    else:
        print('[SKIP] 针4：LLM_MODELS 已存在')
else:
    print('[SKIP] 针4：.env 不存在——请确认路径')
print('===== 落盘完成，重启 uvicorn 后验证 =====')
