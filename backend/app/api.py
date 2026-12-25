import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from .config import settings
from .database import get_db
from .models import User, Character, Conversation, Message, StoryNode, MemoryEntry
from .security import create_token, get_current_user
from .services import chat_service, style_service, memory_service
from .services.llm_client import llm

router = APIRouter()

class LoginIn(BaseModel):
    device_id: str | None = None
    phone: str | None = None

@router.post("/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = None
    if body.phone:
        user = db.query(User).filter(User.phone == body.phone).first()
    elif body.device_id:
        user = db.query(User).filter(User.device_id == body.device_id).first()
    if not user:
        user = User(device_id=body.device_id, phone=body.phone)
        db.add(user); db.commit(); db.refresh(user)
    return {"token": create_token(user.id), "user_id": user.id,
            "style_sync_on": user.style_sync_on, "is_pro": user.is_pro}

@router.get("/quota/me")
def quota_me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.is_pro:
        return {"is_pro": True, "quota_left": None}
    return {"is_pro": False,
            "quota_left": max(0, settings.free_rounds_per_day
                              - chat_service.quota_used_today(db, user.id))}

@router.get("/characters")
def list_characters(db: Session = Depends(get_db)):
    from pathlib import Path
    mf = Path(__file__).resolve().parent / "web" / "heroes" / "manifest.json"
    manifest = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {}
    out = []
    for c in db.query(Character).filter(Character.is_active == True).all():
        s = manifest.get(c.name, {})
        out.append({"id": c.id, "name": c.name, "tagline": c.tagline,
                    "avatar_url": c.avatar_url,
                    "avatar_set": {k: "/heroes/" + v["file"] for k, v in s.items()},
                    "greeting": c.greeting})
    return out
class ConvIn(BaseModel):
    character_id: int

@router.post("/conversations")
def create_conversation(body: ConvIn, user: User = Depends(get_current_user),
                        db: Session = Depends(get_db)):
    ch = db.get(Character, body.character_id)
    if not ch:
        raise HTTPException(404, "角色不存在")
    conv = Conversation(user_id=user.id, character_id=body.character_id)
    db.add(conv); db.commit(); db.refresh(conv)
    return {"id": conv.id, "greeting": ch.greeting}

@router.get("/conversations/{conv_id}/messages")
def get_messages(conv_id: int, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    conv = db.get(Conversation, conv_id)
    if not conv or conv.user_id != user.id:
        raise HTTPException(404, "会话不存在")
    return [{"role": m.role, "content": m.content}
            for m in db.query(Message)
                       .filter(Message.conversation_id == conv_id)
                       .order_by(Message.id).all()]

class MsgIn(BaseModel):
    content: str



@router.delete("/conversations/{conv_id}/messages/last")
def undo_last_round(conv_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """重roll：撤回最后一轮（该条用户消息及其后所有AI消息），total_turns回退，原文返回前端"""
    from .models import Conversation, Message
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv or conv.user_id != user.id:
        raise HTTPException(status_code=404, detail="会话不存在")
    msgs = db.query(Message).filter(Message.conversation_id == conv_id).order_by(Message.id.desc()).all()
    idx = next((i for i, m in enumerate(msgs) if m.role == "user"), None)
    if idx is None:
        raise HTTPException(status_code=404, detail="没有可撤回的用户消息")
    restored = msgs[idx].content
    for m in msgs[: idx + 1]:
        db.delete(m)
    conv.total_turns = max(0, (conv.total_turns or 0) - 1)
    db.commit()
    return {"ok": True, "restored_text": restored, "total_turns": conv.total_turns}




@router.get("/llm/status")
def llm_status(user: User = Depends(get_current_user)):
    from .services.llm_client import llm
    return llm.status()

@router.post("/llm/ping")
async def llm_ping(user: User = Depends(get_current_user)):
    from .services.llm_client import llm
    return await llm.probe()

@router.post("/conversations/{conv_id}/messages")
async def send(conv_id: int, body: MsgIn, user: User = Depends(get_current_user),
               db: Session = Depends(get_db)):
    conv = db.get(Conversation, conv_id)
    if not conv or conv.user_id != user.id:
        raise HTTPException(404, "会话不存在")
    try:
        result = await chat_service.send_message(db, user, conv, body.content)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail="山里信号不好，她的话没能传来——稍后再试一次")
    if not user.is_pro:
        result["quota_left"] = max(0, settings.free_rounds_per_day
                                   - chat_service.quota_used_today(db, user.id))
    return result

@router.get("/debug/llm-ping")
async def llm_ping():
    """一键诊断：浏览器打开 /api/debug/llm-ping 即可看到 LLM 连通的真实原因"""
    if not settings.llm_api_key:
        return {"ok": False,
                "error": "DEEPSEEK_API_KEY 未加载：检查 backend/.env 是否存在且已保存真实key，然后重启服务"}
    try:
        reply = await llm.chat([{"role": "user", "content": "请只回复两个字：OK"}],
                               temperature=0.1)
        return {"ok": True, "reply": reply}
    except RuntimeError as e:
        return {"ok": False, "error": str(e)}

@router.get("/style/me")
def my_style(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    card = style_service.get_latest_card(db, user.id)
    total_turns = sum(c.total_turns for c in
                      db.query(Conversation).filter(Conversation.user_id == user.id))
    return {"style_sync_on": user.style_sync_on,
            "card": card.data if card else None,
            "card_version": card.version if card else 0,
            "estimated_fusion": style_service.compute_fusion(0.3, total_turns)}

class ToggleIn(BaseModel):
    on: bool

@router.post("/style/toggle")
def toggle_style(body: ToggleIn, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    user.style_sync_on = body.on
    db.commit()
    return {"style_sync_on": user.style_sync_on}

@router.post("/style/extract")
async def force_extract(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    msgs = (db.query(Message).join(Conversation)
              .filter(Conversation.user_id == user.id)
              .order_by(Message.id.desc()).limit(40).all())[::-1]
    card = await style_service.extract_and_save(
        db, user.id, [{"role": m.role, "content": m.content} for m in msgs], 0)
    return {"ok": bool(card), "card": card.data if card else None}

@router.get("/memories/{character_id}")
def list_memories(character_id: int, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    rows = (db.query(MemoryEntry)
              .filter(MemoryEntry.user_id == user.id,
                      MemoryEntry.character_id == character_id)
              .order_by(MemoryEntry.created_at.desc()).limit(50).all())
    return [{"content": r.content, "kind": r.kind, "created_at": str(r.created_at)}
            for r in rows]

@router.get("/story/{line_key}/nodes")
def story_nodes(line_key: str, db: Session = Depends(get_db)):
    return [{"node_key": n.node_key, "title": n.title, "is_end": n.is_end,
             "options": n.options}
            for n in db.query(StoryNode).filter(StoryNode.line_key == line_key).all()]

class EnterIn(BaseModel):
    line_key: str

@router.post("/story/enter")
def enter_story(body: EnterIn, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    start = (db.query(StoryNode)
               .filter(StoryNode.line_key == body.line_key)
               .order_by(StoryNode.id).first())
    if not start:
        raise HTTPException(404, "剧情线不存在")
    conv = db.query(Conversation).filter(Conversation.user_id == user.id).first()
    if not conv:
        raise HTTPException(400, "请先创建会话")
    conv.line_key, conv.current_node_key = body.line_key, start.node_key
    db.commit()
    return {"node": {"node_key": start.node_key, "title": start.title,
                     "content": start.content, "options": start.options}}

class ChooseIn(BaseModel):
    option_index: int

@router.post("/story/choose")
async def choose(body: ChooseIn, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.user_id == user.id).first()
    if not conv or not conv.line_key:
        raise HTTPException(400, "尚未进入剧情")
    node = (db.query(StoryNode)
              .filter(StoryNode.line_key == conv.line_key,
                      StoryNode.node_key == conv.current_node_key).first())
    if not node or body.option_index >= len(node.options or []):
        raise HTTPException(400, "无效选项")
    nxt = (db.query(StoryNode)
             .filter(StoryNode.line_key == conv.line_key,
                     StoryNode.node_key == node.options[body.option_index]["next"]).first())
    conv.current_node_key = nxt.node_key
    memory_written = None
    if nxt.memory_text:
        await memory_service.add_memory(db, user.id, conv.character_id,
                                        nxt.memory_text, importance=0.9)
        memory_written = nxt.memory_text
    db.commit()
    return {"node": {"node_key": nxt.node_key, "title": nxt.title,
                     "content": nxt.content, "options": nxt.options,
                     "is_end": nxt.is_end},
            "memory_written": memory_written}

@router.get("/home")
def home(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """旅程中心聚合接口：继续旅程 + 未开聊角色 + 足迹统计 + 最近共同经历"""
    from pathlib import Path
    mf = Path(__file__).resolve().parent / "web" / "heroes" / "manifest.json"
    manifest = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {}

    def avatar_set_of(name: str):
        s = manifest.get(name, {})
        return {k: "/heroes/" + v["file"] for k, v in s.items()}

    convs = (db.query(Conversation).filter(Conversation.user_id == user.id)
             .order_by(Conversation.updated_at.desc()).all())
    active, seen_ids, total_turns = [], set(), 0
    for cv in convs:
        ch = db.get(Character, cv.character_id)
        seen_ids.add(ch.id)
        total_turns += cv.total_turns
        last = (db.query(Message).filter(Message.conversation_id == cv.id)
                .order_by(Message.id.desc()).first())
        mem = (db.query(MemoryEntry)
               .filter(MemoryEntry.user_id == user.id,
                       MemoryEntry.character_id == ch.id).count())
        active.append({
            "conv_id": cv.id, "character_id": ch.id, "name": ch.name,
            "tagline": ch.tagline, "greeting": ch.greeting,
            "avatar_set": avatar_set_of(ch.name),
            "affinity": round(cv.affinity, 2), "turns": cv.total_turns,
            "fusion": style_service.compute_fusion(cv.affinity, cv.total_turns),
            "memories": mem,
            "last_msg": (last.content[:48] if last else "")})
    all_chars = db.query(Character).filter(Character.is_active == True).all()
    fresh = [{"id": c.id, "name": c.name, "tagline": c.tagline,
              "greeting": c.greeting, "avatar_set": avatar_set_of(c.name), "avatar_url": c.avatar_url or ""}
             for c in all_chars if c.id not in seen_ids]
    mems = (db.query(MemoryEntry).filter(MemoryEntry.user_id == user.id)
            .order_by(MemoryEntry.created_at.desc()).limit(4).all())
    card = style_service.get_latest_card(db, user.id)
    return {"active": active, "fresh": fresh,
            "totals": {"turns": total_turns, "conversations": len(active),
                       "style_version": card.version if card else 0},
            "recent_memories": [m.content for m in mems]}

@router.get("/avatar_pool")
def avatar_pool():
    from pathlib import Path
    d = Path(__file__).resolve().parent / "web" / "heroes"
    return ["/heroes/" + p.name for p in sorted(d.glob("*.png"))
            if p.suffix == ".png" and not p.stem.startswith("preview")]

class CharIn(BaseModel):
    name: str
    tagline: str = ""
    persona: str = ""
    greeting: str = ""
    avatar_url: str = ""

@router.post("/characters")
def create_character(body: CharIn, db: Session = Depends(get_db)):
    if not body.name.strip():
        raise HTTPException(400, "名字不能为空")
    ch = Character(name=body.name.strip(), tagline=body.tagline,
                   persona=body.persona or "你是用户自建角色，依照人设描述自然演绎。",
                   greeting=body.greeting or "……你来了。我们从不认识开始，慢慢聊。",
                   avatar_url=body.avatar_url, is_active=True)
    db.add(ch); db.commit(); db.refresh(ch)
    return {"id": ch.id, "name": ch.name}
