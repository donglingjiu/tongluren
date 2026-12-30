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
    chapter: int | None = None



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
        result = await chat_service.send_message(db, user, conv, body.content, chapter=body.chapter)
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


# ====== 剧情配图（文生图，缓存复用，失败降级静态图库） ======
from .services import image_service

class SceneImgIn(BaseModel):
    line_key: str
    node_key: str
    scene_desc: str            # 场景描述：默认取节点content，也可用户自定义
    scene_tag: str = "default" # 同一节点多场景时区分，如 sunset/rain
    character_name: str = ""   # 外观卡角色名，如 苏离

@router.post("/story/scene-image")
async def make_scene_image(body: SceneImgIn,
                           user: User = Depends(get_current_user),
                           db: Session = Depends(get_db)):
    url = await image_service.generate_scene_image(
        body.line_key, body.node_key, body.scene_desc,
        body.scene_tag, body.character_name)
    if url:
        node = (db.query(StoryNode)
                  .filter(StoryNode.line_key == body.line_key,
                          StoryNode.node_key == body.node_key).first())
        if node:
            node.scene_image = url   # 复用模型已有字段，前端可直接读
            db.commit()
    return {"ok": bool(url), "url": url}

# ====== 图库列表：该剧情线下全部已生成配图 ======
@router.get("/story/scene-images")
def list_scene_images(line_key: str = "",
                      user: User = Depends(get_current_user)):
    from pathlib import Path as _P
    base = _P(__file__).resolve().parent / "web" / "scenes" / line_key
    if not line_key or not base.exists():
        return {"line_key": line_key, "items": []}
    items = [{"url": f"/api/scene-file/{line_key}/{f.name}", "name": f.name,
              "size_kb": round(f.stat().st_size / 1024, 1)}
             for f in sorted(base.glob("*.png"),
                             key=lambda x: x.stat().st_mtime, reverse=True)]
    return {"line_key": line_key, "items": items}

# ====== api-ext：图片API化 + 图库列表 + 模型信息（自验证：启动时应看到下方print） ======
print("[api-ext] scene-file / scene-images / llm-info 路由注册完成")
from pathlib import Path as _PxPath
from fastapi.responses import FileResponse as _FileResp

@router.get("/scene-file/{line_key}/{filename}")
def serve_scene_file(line_key: str, filename: str):
    if any(bad in filename for bad in ("/", "\\", "..")):
        raise HTTPException(400, "非法文件名")
    f = _PxPath(__file__).resolve().parent / "web" / "scenes" / line_key / filename
    if not f.exists():
        raise HTTPException(404, "图片不存在")
    return _FileResp(f)

def list_scene_images(line_key: str = "",
                      user: User = Depends(get_current_user)):
    base = _PxPath(__file__).resolve().parent / "web" / "scenes" / line_key
    if not line_key or not base.exists():
        return {"line_key": line_key, "items": []}
    items = [{"url": f"/api/scene-file/{line_key}/{f.name}", "name": f.name,
              "size_kb": round(f.stat().st_size / 1024, 1)}
             for f in sorted(base.glob("*.png"),
                             key=lambda x: x.stat().st_mtime, reverse=True)]
    return {"line_key": line_key, "items": items}

@router.get("/debug/llm-info")
def llm_info():
    return {"resolved_model": llm.current_model,
            "candidates": settings.llm_candidates}

# ====== sse-ext：流式对话端点（跨模块复用chat_service组件，行为对齐send_message） ======
print("[sse-ext] messages/stream 路由注册完成")
from fastapi.responses import StreamingResponse
from .services import safety_service
from .services.llm_client import stream_chat

class StreamIn(BaseModel):
    content: str
    chapter: int | None = None

def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

@router.post("/conversations/{conv_id}/messages/stream")
async def send_message_stream(conv_id: int, body: StreamIn,
                              user: User = Depends(get_current_user),
                              db: Session = Depends(get_db)):
    conv = db.get(Conversation, conv_id)
    if not conv or conv.user_id != user.id:
        raise HTTPException(404, "会话不存在")

    async def gen():
        try:
            # ① 配额硬拦截
            if chat_service.quota_used_today(db, user.id) >= settings.free_rounds_per_day:
                yield _sse("error", {"detail": "今天的免费对话轮数用完啦（每日10轮）。次日恢复～"}); return
            # ② 输入安全（对齐：不推进回合、不扣配额）
            _safe = safety_service.check_input(body.content)
            if _safe:
                yield _sse("delta", {"t": _safe})
                yield _sse("done", {"scene": "", "reply": _safe, "choices": [], "mode": "safe",
                                    "turns": conv.total_turns, "chapter_title": "", "chapter_idx": 0,
                                    "affinity": round(conv.affinity, 2), "quota_left": -1})
                return
            # ③ 用户消息落盘 + 剧本时钟推进（与send_message逐字对齐）
            ch = db.get(Character, conv.character_id)
            db.add(Message(conversation_id=conv.id, role="user", content=body.content))
            conv.total_turns += 1
            db.commit()
            # ④ 取数：记忆 / 风格 / 导演
            try:
                memories = await memory_service.search(db, user.id, conv.character_id, body.content)
            except Exception:
                memories = []
            _card = style_service.get_latest_card(db, user.id)
            if conv.style_sync_on and _card is not None:
                fusion = style_service.compute_fusion(conv.affinity, conv.total_turns)
                style_prompt = style_service.build_style_prompt(_card.data, fusion)
            else:
                style_prompt = ""
            _round = chat_service._director(conv)
            _round_choices = _round.get("choices") or []
            yield _sse("meta", {"mode": _round["mode"], "chapter_title": _round.get("chapter_title", ""),
                                "chapter_idx": _round.get("chapter_idx", 1), "choices": _round_choices})
            # ⑤a narration：预写直出，不调LLM
            if _round["mode"] == "narration":
                _eff = chat_service._apply_effect(conv, body.content)
                if _eff is not None:
                    conv.affinity = min(1.0, round(conv.affinity + _eff, 4))

                # [M4] choice旗标结算落库（promise/careful/grit...）
                _flag_hit = None
                for _ep in (chat_service._data.get("episodes") or []):
                    for _r in (_ep.get("rounds") or {}).values():
                        for _c in (_r.get("choices") or []):
                            if _c.get("text") == body.content and (_c.get("effect") or {}).get("flag"):
                                _flag_hit = _c["effect"]["flag"]
                if _flag_hit:
                    conv.flags = list(conv.flags or []) + ([] if _flag_hit in (conv.flags or []) else [_flag_hit])
                reply = _round["text"]
                db.add(Message(conversation_id=conv.id, role="scene", content=reply))
                db.commit()
                _sc = (chat_service._CHAPTER_SCENES.get(body.chapter) if body.chapter is not None
                       else (chat_service._data.get("episodes", [])[_round.get("chapter_idx", 1) - 1].get("scene", "") if 0 < _round.get("chapter_idx", 1) <= len(chat_service._data.get("episodes", [])) else "")) or ""
                yield _sse("delta", {"t": reply})
                yield _sse("done", {"scene": _sc, "reply": reply, "choices": _round_choices,
                                    "chapter_title": _round.get("chapter_title", ""),
                                    "chapter_idx": _round.get("chapter_idx", 1), "mode": "narration",
                                    "affinity": round(conv.affinity, 2), "turns": conv.total_turns,
                                    "quota_left": max(0, settings.free_rounds_per_day - chat_service.quota_used_today(db, user.id))})
                return
            # ⑤b line/roam：流式生成
            _script_ctx = ""
            if _round["mode"] == "line":
                _script_ctx = f"导演指示【{_round.get('direction','')}】。本回合台词为预写剧本，内容与信息不可改，按导演指示微调语气使其自然：{_round['text']}"
            elif _round["mode"] == "roam":
                _script_ctx = f"自由漫游模式：{_round['hook']} 情绪基调：{_round['mood']}"
            _sc_anchor = chat_service.SCENE_ANCHOR.get(_round.get('scene', ''), '')
            if _sc_anchor:
                _script_ctx += f"\n【当前时空（必须严格遵守）】{_sc_anchor}。回复里的（旁白）与【神态】只能发生在当前时空内，严禁提前描写尚未到达的场景。"
            history = (db.query(Message).filter(Message.conversation_id == conv.id)
                       .order_by(Message.id.desc()).limit(settings.context_window).all())[::-1]
            sys_prompt = chat_service._assemble_system_prompt(ch, style_prompt, memories, _script_ctx, conv.affinity)
            msgs = [{"role": "system", "content": sys_prompt}] + \
                   [{"role": ("assistant" if m.role == "scene" else m.role), "content": m.content} for m in history]
            buf, reply, _llm_failed = [], "", False
            try:
                async for piece in stream_chat(msgs):
                    buf.append(piece)
                    yield _sse("delta", {"t": piece})
                reply = "".join(buf)
                _fixed = safety_service.check_output(reply)
                if _fixed and _fixed != reply:
                    reply = _fixed
                    yield _sse("replace", {"t": reply})   # 安全修正全文，前端以replace/done为准
            except Exception as _le:
                if _round["mode"] != "line":
                    db.commit()
                    yield _sse("error", {"detail": f"LLM调用失败: {_le}"}); return
                reply = _round["text"]; _llm_failed = True
                print('[llm] fail -> 预写兜底 (line)')
            # ⑥ assistant入库 + 好感度结算
            db.add(Message(conversation_id=conv.id, role="assistant", content=reply))
            _eff = chat_service._apply_effect(conv, body.content)
            conv.affinity = min(1.0, round(conv.affinity + (_eff if _eff is not None
                               else chat_service._affinity_delta(body.content)), 4))
            # ⑦ 周期性沉淀（不阻塞）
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
            _sc = (chat_service._CHAPTER_SCENES.get(body.chapter) if body.chapter is not None
                   else (chat_service._data.get("episodes", [])[_round.get("chapter_idx", 1) - 1].get("scene", "") if 0 < _round.get("chapter_idx", 1) <= len(chat_service._data.get("episodes", [])) else "")) or ""
            yield _sse("done", {"scene": _sc, "reply": reply, "choices": _round_choices,
                                "chapter_title": _round.get("chapter_title", ""),
                                "chapter_idx": _round.get("chapter_idx", 1), "mode": _round["mode"],
                                "affinity": round(conv.affinity, 2), "turns": conv.total_turns,
                                "quota_left": max(0, settings.free_rounds_per_day - chat_service.quota_used_today(db, user.id))})
        except Exception as e:
            yield _sse("error", {"detail": f"{type(e).__name__}: {e}"})

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "Connection": "keep-alive",
                                      "X-Accel-Buffering": "no"})
