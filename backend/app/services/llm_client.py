import asyncio, httpx, re, json, traceback
from ..config import settings

_resolved_model: str | None = None
_resolve_lock = asyncio.Lock()

async def resolve_model() -> str:
    """免费模型自动探测：候选逐个最小请求(max_tokens=1)，首个HTTP200者锁定。
    显式配置的LLM_MODEL优先；429/404等自动跳过；进程内缓存，仅首次调用探测。"""
    global _resolved_model
    if _resolved_model:
        return _resolved_model
    async with _resolve_lock:
        if _resolved_model:
            return _resolved_model
        cands = []
        if settings.llm_model:
            cands.append(settings.llm_model)
        cands += [m.strip() for m in settings.llm_candidates.split(",") if m.strip()]
        tried, errors = [], []
        async with httpx.AsyncClient(timeout=15) as cli:
            for m in cands:
                if m in tried:
                    continue
                tried.append(m)
                try:
                    r = await cli.post(
                        f"{settings.llm_base_url}/chat/completions",
                        headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                        json={"model": m, "messages": [{"role": "user", "content": "hi"}],
                              "max_tokens": 1})
                    if r.status_code == 200:
                        globals()["_resolved_model"] = m
                        print(f"[llm] 免费模型自动探测锁定: {m}（共试{len(tried)}个候选）")
                        return m
                    errors.append(f"{m}: HTTP {r.status_code} {r.text[:60]}")
                except Exception as e:
                    errors.append(f"{m}: {type(e).__name__}")
        globals()["_resolved_model"] = settings.llm_model or cands[-1]
        print("[llm] 全部候选不可用，回退最后候选（对话时将报真实错误）：\n  " + "\n  ".join(errors))
        return _resolved_model

class LLMClient:
    """OpenAI 兼容协议客户端，全异步，唯一LLM出入口；自动探测免费模型"""

    @property
    def current_model(self) -> str | None:
        return _resolved_model

    async def chat(self, messages: list[dict], temperature: float = 0.85,
                   json_mode: bool = False) -> str:
        model = await resolve_model()
        body = {"model": model, "messages": messages, "temperature": temperature}
        headers = {"Authorization": f"Bearer {settings.llm_api_key}",
                   "Content-Type": "application/json"}
        try:
            async with httpx.AsyncClient(timeout=settings.llm_timeout) as cli:
                r = await cli.post(f"{settings.llm_base_url}/chat/completions",
                                   headers=headers, json=body)
                if r.status_code != 200:
                    raise RuntimeError(f"LLM HTTP {r.status_code}: {r.text[:300]}")
                data = r.json()
                try:
                    return data["choices"][0]["message"]["content"]
                except (KeyError, IndexError) as e:
                    raise RuntimeError(
                        f"LLM响应结构异常: {json.dumps(data, ensure_ascii=False)[:300]}") from e
        except RuntimeError:
            raise
        except Exception as e:
            traceback.print_exc()
            raise RuntimeError(f"LLM调用失败: {type(e).__name__}: {e}")

    async def embed(self, texts: list[str]) -> list[list[float]] | None:
        if not settings.emb_key:
            return None
        try:
            async with httpx.AsyncClient(timeout=30) as cli:
                r = await cli.post(f"{settings.emb_base_url}/embeddings",
                    headers={"Authorization": f"Bearer {settings.emb_key}"},
                    json={"model": settings.embedding_model, "input": texts})
                if r.status_code != 200:
                    print(f"[llm] embed HTTP {r.status_code}: {r.text[:200]}")
                    return None
                return [d["embedding"] for d in r.json()["data"]]
        except Exception as e:
            traceback.print_exc()
            return None  # 保持降级语义：检索自动切换关键词路径

def extract_json(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else {}

llm = LLMClient()

# ====== stream-ext：流式对话底层（独立生成器，复用模型锁定与配置） ======
async def stream_chat(messages: list[dict], temperature: float = 0.85):
    """OpenAI兼容SSE流式：逐段yield文本增量；自动复用resolve_model()锁定的免费模型"""
    model = await resolve_model()
    body = {"model": model, "messages": messages,
            "temperature": temperature, "stream": True}
    headers = {"Authorization": f"Bearer {settings.llm_api_key}",
               "Content-Type": "application/json"}
    try:
        async with httpx.AsyncClient(timeout=settings.llm_timeout) as cli:
            async with cli.stream("POST", f"{settings.llm_base_url}/chat/completions",
                                  headers=headers, json=body) as r:
                if r.status_code != 200:
                    raw = await r.aread()
                    raise RuntimeError(f"LLM HTTP {r.status_code}: {raw[:300]!r}")
                async for line in r.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    payload = line[5:].strip()
                    if payload == "[DONE]":
                        break
                    if not payload:
                        continue
                    try:
                        choices = json.loads(payload).get("choices") or [{}]
                        piece = ((choices[0].get("delta") or {}).get("content")) or ""
                        if piece:
                            yield piece
                    except (KeyError, IndexError, json.JSONDecodeError, ValueError):
                        continue
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(f"LLM流式调用失败: {type(e).__name__}: {e}")