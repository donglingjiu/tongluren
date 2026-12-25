# -*- coding: utf-8 -*-
import asyncio
from app.database import SessionLocal
from app.models import Conversation, Message, MemoryEntry, StyleCard
from app.services import memory_service, style_service
from app.config import settings

async def main():
    db = SessionLocal()
    conv = db.query(Conversation).order_by(Conversation.id.desc()).first()
    ms = db.query(Message).filter(Message.conversation_id == conv.id).order_by(Message.id.desc()).limit(16).all()[::-1]
    recent = [{"role": ("assistant" if m.role == "scene" else m.role), "content": m.content} for m in ms]
    await memory_service.summarize_dialogue(db, conv.user_id, conv.character_id, recent)
    print('MemoryEntry total:', db.query(MemoryEntry).count())
    hits = await memory_service.search(db, conv.user_id, conv.character_id, '登顶 篝火')
    print('search hits:', hits)
    card = await style_service.extract_and_save(db, conv.user_id, recent, conv.total_turns)
    print('StyleCard version:', card.version if card else None)
    if card:
        fp = style_service.build_style_prompt(card.data, style_service.compute_fusion(conv.affinity, conv.total_turns))
        print('style prompt head:', fp[:80])
    db.close()

asyncio.run(main())
