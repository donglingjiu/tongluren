"""流式诊断：验证 glm-5.3-flash 的 SSE 增量输出行为"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.services.llm_client import llm, stream_chat

async def main():
    if not llm.current_model:
        await __import__("app.services.llm_client", fromlist=["resolve_model"]).resolve_model()
    print(f"锁定模型: {llm.current_model}\n--- 流式输出 ---")
    buf, n = [], 0
    async for piece in stream_chat(
            [{"role": "user", "content": "用三句话描写清晨武功山金顶日出的场景，画面感强"}],
            temperature=0.9):
        n += 1
        buf.append(piece)
        print(piece, end="", flush=True)
    text = "".join(buf)
    print(f"\n\n[流式统计] chunks={n}, chars={len(text)}")
    print("[流式] OK：多段增量输出" if n >= 3 else "[警告] 增量段过少，流式可能未生效")

asyncio.run(main())