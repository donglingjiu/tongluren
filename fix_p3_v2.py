# -*- coding: utf-8 -*-
import io
def load(p): return io.open(p, encoding='utf-8').read()
def save(p, t): io.open(p, 'w', encoding='utf-8', newline='').write(t)

API = r'C:\Users\ghfan\tongluren\backend\app\api.py'
t = load(API)

# 针A：502 detail 剧情化（锚点：inspect L88 实锤）
OLD = 'raise HTTPException(status_code=502, detail=str(e))'
NEW = ('raise HTTPException(status_code=502, detail="山里信号不好，她的话没能传来——稍后再试一次")')
if OLD in t:
    t = t.replace(OLD, NEW, 1); print('[OK] 针A：502 detail 剧情化')
elif '山里信号不好' in t:
    print('[SKIP] 针A：已应用')
else:
    print('[SKIP] 针A：锚点未命中')

# 针B：重roll路由（参数名对齐 {conv_id}，含归属校验）
if 'undo_last_round' in t:
    print('[SKIP] 针B：路由已存在')
else:
    UNDO = '''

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

'''
    KEY = '@router.post("/conversations/{conv_id}/messages")'
    if KEY in t:
        t = t.replace(KEY, UNDO + '\n' + KEY, 1); print('[OK] 针B：重roll路由已插入')
    else:
        print('[SKIP] 针B：POST 锚点未命中')
save(API, t)
print('===== api.py 完成；针C错字/D针前端待侦察v2定位路径后精修 =====')
