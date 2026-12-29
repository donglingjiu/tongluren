"""端到端诊断：自动探测免费模型 → 真实chat调用"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.services.llm_client import llm

async def main():
    reply = await llm.chat(
        [{"role": "user", "content": "请只回复两个字：OK"}], temperature=0.1)
    print(f"\n当前锁定模型: {llm.current_model}\n回复: {reply}")

asyncio.run(main())