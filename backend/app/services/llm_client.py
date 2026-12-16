import httpx, re, json
from ..config import settings

class LLMClient:
    """OpenAI 兼容协议客户端（智谱GLM/DeepSeek/通义通用），全异步，唯一 LLM 出入口"""

    async def chat(self, messages: list[dict], temperature: float = 0.85,
                   json_mode: bool = False) -> str:
        body = {"model": settings.llm_model, "messages": messages,
                "temperature": temperature}
        # 智谱 flash 系对 response_format 支持不稳：靠提示词"只输出JSON"+extract_json兜底
        headers = {"Authorization": f"Bearer {settings.llm_api_key}",
                   "Content-Type": "application/json"}
        try:
            async with httpx.AsyncClient(timeout=settings.llm_timeout) as cli:
                r = await cli.post(f"{settings.llm_base_url}/chat/completions",
                                   headers=headers, json=body)
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            raise RuntimeError(f"LLM接口返回{e.response.status_code}: {e.response.text[:200]}")
        except httpx.RequestError as e:
            raise RuntimeError(f"无法连接LLM接口: {type(e).__name__}: {e}")

    async def embed(self, texts: list[str]) -> list[list[float]] | None:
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
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else {}

llm = LLMClient()
