"""对话引擎编排：配额硬拦截 → 记忆检索 → 风格注入 → 剧情上下文 → LLM
→ 好感度/轮数更新 → 周期性沉淀"""
from datetime import datetime, date
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..config import settings
from ..models import User, Conversation, Character, Message
from .llm_client import llm
# memory_service / style_service 已随风格同化重构移除 (MVP)

import json as _json, os as _os
_D = _os.path.join(_os.path.dirname(__file__), "..", "data", "script.json")
try:
    with open(_D, encoding="utf-8-sig") as _f:
        _data = _json.load(_f)
except Exception:
    _data = {}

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

def _director(conv) -> dict:
    eps = _data.get("episodes", [])
    rpe = _data.get("_rpe", 3)
    t = conv.total_turns
    ep = eps[t // rpe] if (eps and t // rpe < len(eps)) else None
    r = ep.get("rounds", {}).get(str(t)) if ep else None
    if r is not None:
        return {"mode": r.get("type", "line"), "scene": ep.get("scene", "city"), "text": r.get("text", ""), "direction": r.get("direction", ""), "choices": r.get("choices") or []}
    roam = _data.get("roam", {})
    return {"mode": "roam", "scene": "campfire", "text": "", "direction": "", "hook": roam.get("hook", ""), "mood": roam.get("mood", ""), "choices": roam.get("choices") or []}

def _apply_effect(conv, content):
    eps = _data.get("episodes", [])
    rpe = _data.get("_rpe", 3)
    t = conv.total_turns - 1
    ep = eps[t // rpe] if (eps and t // rpe < len(eps)) else None
    r = ep.get("rounds", {}).get(str(t)) if ep else None
    for c in ((r or {}).get("choices") or []):
        if c.get("text") == content:
            e = c.get("effect") or {}
            return float(e.get("affinity", 0.0))
    return None

def _script_episode(turns):
    import json as _json, os as _os
    _p = _os.path.join(_os.path.dirname(__file__), "..", "data", "script.json")
    try:
        with open(_p, encoding="utf-8-sig") as _f:
            _data = _json.load(_f)
    except Exception:
        return None, []
    _rpe = _data.get("rounds_per_episode", 3)
    _eps = []
    for _ch in _data.get("chapters", []):
        for _e in _ch.get("eps", []):
            _eps.append(_e)
    if not _eps:
        return None, []
    _idx = min(int(turns) // _rpe, len(_eps) - 1)
    _e = _eps[_idx]
    return _e, _e.get("choices", [])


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
    parts.append("\n回复格式（小说式）：环境旁白放进中文括号（）；神态小动作用【】标注（如【抬头看你】【把水壶递过来】）；自己的台词写在括号和方括号外且不要加引号；旁白1句+神态1个+台词1-2句；总共不超过140字；不要复述用户的话。")
    return "\n".join(parts)

async def send_message(db: Session, user: User, conv: Conversation, content: str) -> dict:
    # 1. 配额硬拦截（成本红线，不可移到 UI 层）
    if quota_used_today(db, user.id) >= settings.free_rounds_per_day:
        raise QuotaExceeded()

    ch = db.get(Character, conv.character_id)
    db.add(Message(conversation_id=conv.id, role="user", content=content))
    db.flush()  # autoflush=False，必须 flush 否则 LLM 看不到刚发的消息

    # 2. 导演调度（v2: PGC 骨架 + AI 演出）
    memories = []
    fusion = 0.0
    style_prompt = ""
    _round = _director(conv)
    _round_choices = _round.get("choices") or []
    if _round["mode"] == "narration":
        _eff = _apply_effect(conv, content)
        if _eff is not None:
            conv.affinity = min(1.0, round(conv.affinity + _eff, 4))
        reply = _round["text"]
        db.add(Message(conversation_id=conv.id, role="scene", content=reply))
        conv.total_turns += 1
        db.commit()
        return {"scene": _round.get("scene", "city"), "reply": reply, "choices": _round_choices, "mode": "narration", "affinity": round(conv.affinity, 2), "turns": conv.total_turns}
    _script_ctx = ""
    if _round["mode"] == "line":
        _script_ctx = f"导演指示【{_round.get('direction','')}】。本回合台词为预写剧本，内容与信息不可改，按导演指示微调语气使其自然：{_round['text']}"
    elif _round["mode"] == "roam":
        _script_ctx = f"自由漫游模式：{_round['hook']} 情绪基调：{_round['mood']}"

    # 3. 短期上下文 + LLM
    history = (db.query(Message)
                 .filter(Message.conversation_id == conv.id)
                 .order_by(Message.id.desc())
                 .limit(settings.context_window).all())[::-1]
    sys_prompt = _assemble_system_prompt(ch, style_prompt, memories, _script_ctx, conv.affinity)
    msgs = [{"role": "system", "content": sys_prompt}] + \
           [{"role": ("assistant" if m.role == "scene" else m.role), "content": m.content} for m in history]
    reply = await llm.chat(msgs)
    db.add(Message(conversation_id=conv.id, role="assistant", content=reply))

    # 4. 好感度 / 轮数更新
    _eff = _apply_effect(conv, content)
    conv.affinity = min(1.0, round(conv.affinity + (_eff if _eff is not None else _affinity_delta(content)), 4))
    conv.total_turns += 1

    # 5. 周期性沉淀（失败不阻塞主对话）
    recent = [{"role": ("assistant" if m.role == "scene" else m.role), "content": m.content} for m in history]
    if False:  # memory Down (MVP)
        pass
    if False:  # style line deleted
        pass

    db.commit()
    scene = _round.get("scene", "city")
    return {"scene": scene, "reply": reply, "choices": _round_choices,
            "affinity": round(conv.affinity, 2),
            "mode": _round["mode"],
            "turns": conv.total_turns}