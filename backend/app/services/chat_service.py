"""对话引擎编排：配额硬拦截 → 记忆检索 → 风格注入 → 剧情上下文 → LLM
→ 好感度/轮数更新 → 周期性沉淀"""
from datetime import datetime, date
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..config import settings
from ..models import User, Conversation, Character, Message
from .llm_client import llm
from . import memory_service, safety_service, style_service
# memory_service（创新点①共同经历记忆）/ style_service（创新点②语言风格同化）——主链路活模块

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

SCENE_ANCHOR = {
    "city": "出发前夜——城市。旁白必须描写城市元素（素材：街灯、居民楼、装备店货架、背包与装备、夜风、路灯下的人影）。本场景是城市：没有山路、没有林间、没有小路、没有溪流、没有雾气、没有帐篷，现在也还不是清晨爬山的时间。",
    "mountain": "山中首日——进山徒步（山路石阶/雾气/草甸。严禁出现：扎营、帐篷、篝火夜话等营地意象）",
    "campfire": "营地夜话——金顶帐篷与篝火旁（黄昏至夜：星空、篝火、帐篷。严禁出现：清晨赶路、白日徒步意象）",
    "roam": "自由漫谈——山中营地篝火旁（跟随对话自然流动，避免突兀时空跳跃）",
}


def _director(conv) -> dict:
    eps = _data.get("episodes", [])
    rpe = _data.get("_rpe", 3)
    t = conv.total_turns - 1
    ep = eps[t // rpe] if (eps and t // rpe < len(eps)) else None
    r = ep.get("rounds", {}).get(str(t)) if ep else None
    if r is not None:
        return {"mode": r.get("type", "line"), "scene": ep.get("scene", "city"), "text": r.get("text", ""), "direction": r.get("direction", ""), "choices": r.get("choices") or [], "chapter_title": ep.get("title", ""), "chapter_idx": t // rpe + 1}
    roam = _data.get("roam", {})
    return {"mode": "roam", "scene": "campfire", "text": "", "direction": "", "hook": roam.get("hook", ""), "mood": roam.get("mood", ""), "choices": roam.get("choices") or [], "chapter_title": (eps[-1].get("title", "") if eps else ""), "chapter_idx": len(eps)}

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

async def send_message(db: Session, user: User, conv: Conversation, content: str,
                        chapter: int | None = None) -> dict:
    # 1. 配额硬拦截（成本红线，不可移到 UI 层）
    if quota_used_today(db, user.id) >= settings.free_rounds_per_day:
        raise QuotaExceeded()

    _safe = safety_service.check_input(content)
    if _safe:  # 安全拦截：不推进回合、不扣配额、不写记忆
        return {"scene": "", "reply": _safe, "choices": [], "mode": "safe",
                "turns": conv.total_turns, "chapter_title": "", "chapter_idx": 0,
                "affinity": round(conv.affinity, 2), "quota_left": -1}
    ch = db.get(Character, conv.character_id)
    db.add(Message(conversation_id=conv.id, role="user", content=content))
    conv.total_turns += 1  # 回合入口原子推进：并发请求读到的必是新值
    db.commit()  # SQLite 单写锁：user 消息立刻落盘并释放写锁，LLM 调用期间不持锁（防并发 database is locked）

    # 2. 导演调度（v2: PGC 骨架 + AI 演出）
    try:
        memories = await memory_service.search(db, user.id, conv.character_id, content)
    except Exception:
        memories = []
    _card = style_service.get_latest_card(db, user.id)
    if conv.style_sync_on and _card is not None:
        fusion = style_service.compute_fusion(conv.affinity, conv.total_turns)
        style_prompt = style_service.build_style_prompt(_card.data, fusion)
    else:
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
        db.commit()
        _sc = (_CHAPTER_SCENES.get(chapter) if chapter is not None
              else _chapter_scene(_rid_of(_round))) or ""
        return {"scene": _sc, "reply": reply, "choices": _round_choices, "chapter_title": _round.get("chapter_title", ""), "chapter_idx": _round.get("chapter_idx", 1), "mode": "narration", "affinity": round(conv.affinity, 2), "turns": conv.total_turns}
    _script_ctx = ""
    if _round["mode"] == "line":
        _script_ctx = f"导演指示【{_round.get('direction','')}】。本回合台词为预写剧本，内容与信息不可改，按导演指示微调语气使其自然：{_round['text']}"
    elif _round["mode"] == "roam":
        _script_ctx = f"自由漫游模式：{_round['hook']} 情绪基调：{_round['mood']}"

    _sc = SCENE_ANCHOR.get(_round.get('scene', ''), '')
    if _sc:
        _script_ctx += f"\n【当前时空（必须严格遵守）】{_sc}。回复里的（旁白）与【神态】只能发生在当前时空内，严禁提前描写尚未到达的场景。"

# 3. 短期上下文 + LLM
    history = (db.query(Message)
                 .filter(Message.conversation_id == conv.id)
                 .order_by(Message.id.desc())
                 .limit(settings.context_window).all())[::-1]
    sys_prompt = _assemble_system_prompt(ch, style_prompt, memories, _script_ctx, conv.affinity)
    msgs = [{"role": "system", "content": sys_prompt}] + \
           [{"role": ("assistant" if m.role == "scene" else m.role), "content": m.content} for m in history]
    try:
        reply = await llm.chat(msgs)
        reply = safety_service.check_output(reply) or reply
    except Exception:
        if _round["mode"] != "line":
            db.commit()
            raise
        reply = _round["text"]  # 预写兜底：line 失败用预写原文，剧情不断档
        print('[llm] fail -> 预写兜底 (line)')
    db.add(Message(conversation_id=conv.id, role="assistant", content=reply))

    # 4. 好感度 / 轮数更新
    _eff = _apply_effect(conv, content)
    conv.affinity = min(1.0, round(conv.affinity + (_eff if _eff is not None else _affinity_delta(content)), 4))

    # 5. 周期性沉淀（失败不阻塞主对话）
    recent = [{"role": ("assistant" if m.role == "scene" else m.role), "content": m.content} for m in history]
    if conv.total_turns % settings.memory_summary_interval == 0:
        try:
            await memory_service.summarize_dialogue(db, user.id, conv.character_id, recent)
        except Exception as _me:
            print("memory summarize error:", _me)
    if conv.style_sync_on and conv.total_turns % settings.style_extract_interval == 0:
        try:
            await style_service.extract_and_save(db, conv.user_id, recent, conv.total_turns)
        except Exception as _se:
            print("style extract error:", _se)

    db.commit()
    scene = (_CHAPTER_SCENES.get(chapter) if chapter is not None
            else _chapter_scene(_rid_of(_round))) or ""  # P4: chapter优先 章级scene（SCENE_ANCHOR随之点火）
    return {"scene": scene, "reply": reply, "choices": _round_choices, "chapter_title": _round.get("chapter_title", ""), "chapter_idx": _round.get("chapter_idx", 1),
            "affinity": round(conv.affinity, 2),
            "mode": _round["mode"],
            "turns": conv.total_turns}

# ═══ P3-1d: 章级 scene 推导（episodes[].scene — SCENE_ANCHOR 数据源修复）═══
try:
    import os as _os, io as _io, json as _json
except Exception:
    pass

_CHAPTER_SCENES = None

def _rid_of(r):
    """回合对象里探测轮次id（兼容 id/n/round/rid 字段名）"""
    if isinstance(r, dict):
        for k in ('id', 'n', 'round', 'rid'):
            v = r.get(k)
            if isinstance(v, int):
                return v
    return 0

def _chapter_scene(rid):
    global _CHAPTER_SCENES
    try:
        if _CHAPTER_SCENES is None:
            _p = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'data', 'script.json')
            _d = _json.load(_io.open(_p, encoding='utf-8'))
            _CHAPTER_SCENES = {int(e.get('id', 0)): (e.get('scene') or 'city') for e in _d.get('episodes', [])}
        return _CHAPTER_SCENES.get(int(rid) // 3 + 1, 'city')
    except Exception:
        return 'city'
