"""对话引擎编排：配额硬拦截 → 记忆检索 → 风格注入 → 剧情上下文 → LLM
→ 好感度/轮数更新 → 周期性沉淀"""
from datetime import datetime, date
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..config import settings
from ..models import User, Conversation, Character, Message, StoryNode
from .llm_client import llm
from . import memory_service, style_service

POSITIVE_WORDS = ("喜欢", "谢谢", "开心", "爱", "厉害", "绝了", "牛")
MILESTONE_WORDS = ("出发", "登顶", "垭口", "星空", "篝火", "日出", "露营", "扎营")

class QuotaExceeded(HTTPException):
    def __init__(self):
        super().__init__(429, "今天的免费对话轮数用完啦（每日10轮）。次日恢复～")

def quota_used_today(db: Session, user_id: int) -> int:
    start = datetime.combine(date.today(), datetime.min.time())
    return (db.query(Message)
              .join(Conversation, Message.conversation_id == Conversation.id)
              .filter(Conversation.user_id == user_id,
                      Message.role == "user",
                      Message.created_at >= start).count())

def _affinity_delta(content: str) -> float:
    d = 0.01
    if any(w in content for w in POSITIVE_WORDS): d += 0.03
    if any(w in content for w in MILESTONE_WORDS): d += 0.02
    return d

def _assemble_system_prompt(ch: Character, style_prompt: str,
                            memories: list[str], story_ctx: str, affinity: float) -> str:
    parts = [ch.persona, f"\n【当前好感度】{affinity:.2f}/1.00（越高越亲近、越主动关心对方）"]
    if story_ctx:
        parts.append(f"\n【剧情当前节点】{story_ctx}")
    if memories:
        parts.append("\n【你们的共同经历记忆】（像老朋友一样自然地主动提起）：" +
                     "；".join(f"《{m}》" for m in memories))
    if style_prompt:
        parts.append("\n" + style_prompt)
    parts.append("\n回复格式（小说式）：环境/动作/神态的旁白放进中文括号（），自己的台词写在括号外；旁白1-2句+台词1-2句；总共不超过140字；不要复述用户的话。")
    return "\n".join(parts)

async def send_message(db: Session, user: User, conv: Conversation, content: str) -> dict:
    # 1. 配额硬拦截（成本红线，不可移到 UI 层）
    if not user.is_pro and quota_used_today(db, user.id) >= settings.free_rounds_per_day:
        raise QuotaExceeded()

    ch = db.get(Character, conv.character_id)
    db.add(Message(conversation_id=conv.id, role="user", content=content))
    db.flush()  # autoflush=False，必须 flush 否则 LLM 看不到刚发的消息

    # 2. 记忆检索 + 风格注入 + 剧情上下文
    memories = await memory_service.search(db, user.id, conv.character_id, content)
    fusion = style_service.compute_fusion(conv.affinity, conv.total_turns)
    style_prompt = ""
    if user.style_sync_on and conv.style_sync_on:
        card = style_service.get_latest_card(db, user.id)
        style_prompt = style_service.build_style_prompt(card.data if card else None, fusion)
    story_ctx = ""
    if conv.current_node_key:
        node = (db.query(StoryNode)
                  .filter(StoryNode.line_key == conv.line_key,
                          StoryNode.node_key == conv.current_node_key).first())
        if node:
            opts = " / ".join(o.get("label", "") for o in (node.options or []))
            story_ctx = f"{node.title}：{node.content[:200]}" + \
                        (f"（可选行动：{opts}）" if opts else "")

    # 3. 短期上下文 + LLM
    history = (db.query(Message)
                 .filter(Message.conversation_id == conv.id)
                 .order_by(Message.id.desc())
                 .limit(settings.context_window).all())[::-1]
    sys_prompt = _assemble_system_prompt(ch, style_prompt, memories, story_ctx, conv.affinity)
    msgs = [{"role": "system", "content": sys_prompt}] + \
           [{"role": m.role, "content": m.content} for m in history]
    reply = await llm.chat(msgs)
    db.add(Message(conversation_id=conv.id, role="assistant", content=reply))

    # 4. 好感度 / 轮数更新
    conv.affinity = min(1.0, round(conv.affinity + _affinity_delta(content), 4))
    conv.total_turns += 1

    # 5. 周期性沉淀（失败不阻塞主对话）
    recent = [{"role": m.role, "content": m.content} for m in history]
    if conv.total_turns % settings.memory_summary_interval == 0:
        await memory_service.summarize_dialogue(db, user.id, conv.character_id, recent[-16:])
    if conv.total_turns % settings.style_extract_interval == 0:
        await style_service.extract_and_save(db, user.id, recent, conv.total_turns)

    db.commit()
    scene = "campfire" if (conv.affinity >= 0.62 or "campfire" in (conv.events_done or [])) else ("mountain" if (conv.affinity >= 0.30 or conv.current_node_key) else "city")
    return {"scene": scene, "reply": reply,
            "affinity": round(conv.affinity, 2),
            "style_fusion": fusion,
            "turns": conv.total_turns}
