# -*- coding: utf-8 -*-
"""P3 批量修复：错字 / 剧情化兜底 / 重roll路由 / 后端detail /（chip扩容+好感delta 需侦察后精修）"""
import io, re

def load(p): return io.open(p, encoding='utf-8').read()
def save(p, t): io.open(p, 'w', encoding='utf-8', newline='').write(t)

def patch(text, old, new, label):
    if old not in text:
        print(f'[SKIP] {label}：锚点未命中（可能已应用/结构不同）'); return text, False
    print(f'[OK]   {label}')
    return text.replace(old, new, 1), True

def re_patch(text, pattern, new, label):
    if not re.search(pattern, text):
        print(f'[SKIP] {label}：正则未命中'); return text, False
    print(f'[OK]   {label}')
    return re.sub(pattern, new, text, count=1), True

done = 0

# ── 针1：script.json 错字"帐囧"→"帐篷"（全局替换）──
P1 = r'C:\Users\ghfan\tongluren\backend\data\script.json'
t = load(P1)
n = t.count('帐囧')
if n:
    t = t.replace('帐囧', '帐篷'); save(P1, t)
    print(f'[OK]   针1 错字修复：帐囧→帐篷 ×{n}'); done += 1
else:
    print('[SKIP] 针1：script.json 无"帐囧"（已修过？）')

# ── 针2：api.py 加 DELETE 重roll 路由（插在 messages POST 定义之前）──
P2 = r'C:\Users\ghfan\tongluren\backend\app\api.py'
t2 = load(P2)
UNDO = '''

@router.delete("/conversations/{cid}/messages/last")
def undo_last_round(cid: int, user=Depends(get_current_user), db=Depends(get_db)):
    """重roll：撤回最后一轮（用户消息及其后所有AI消息），total_turns回退，原文返回前端"""
    from .models import Conversation, Message
    conv = db.query(Conversation).filter(Conversation.id == cid).first()
    if not conv:
        raise HTTPException(status_code=404, detail="会话不存在")
    msgs = db.query(Message).filter(Message.conversation_id == cid).order_by(Message.id.desc()).all()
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
m = re.search(r'@router\.post\([\'"]/conversations/\{cid\}/messages[\'"]', t2)
if 'undo_last_round' in t2:
    print('[SKIP] 针2：重roll路由已存在')
elif m and 'get_current_user' in t2 and 'HTTPException' in t2:
    t2 = t2[:m.start()] + UNDO + t2[m.start():]
    save(P2, t2); print('[OK]   针2 重roll路由：已插入 api.py'); done += 1
else:
    print('[SKIP] 针2：POST messages 锚点或依赖名未命中——请对照 inspect 输出调整')

# ── 针3：chat_service 502 detail 剧情化 ──
P3 = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
t3 = load(P3)
t3, ok = re_patch(t3,
    r'(HTTPException\(\s*status_code\s*=\s*502\s*,\s*detail\s*=\s*["\'])[^"\']*("\')',
    r'\g<1>山里信号不好，她的话没能传来——稍后再试一次\g<2>',
    '针3 502 detail 剧情化')
if ok: save(P3, t3); done += 1

# ── 针4：read_page.dart "……"占位 → 话术池 ──
P4 = r'C:\Users\ghfan\tongluren\frontend\lib\read_page.dart'
t4 = load(P4)
POOL = '''
// P3: LLM失败兜底话术池（剧情化，替代裸"……"）
const List<String> kFallbackLines = [
  '（信号断续，她的声音隔着风传得很远）山里信号不好，刚才没听清——你再说一遍？',
  '（她发出半条消息又撤回，片刻后补上）……风太大了，信号被吹跑了。',
  '（隔了一会儿，页面才刷新出来）山里没信号，刚才掉线了。你刚说到哪了？',
];
String pickFallback() => kFallbackLines[DateTime.now().millisecondsSinceEpoch % kFallbackLines.length];
'''
t4, ok1 = patch(t4, "import 'package:flutter/material.dart';",
                "import 'package:flutter/material.dart';" + POOL, '针4a 话术池注入')
t4, ok2 = patch(t4, "_items.add('……')", "_items.add(pickFallback())", '针4b 占位替换')
if 'add("……")' in t4:
    t4, _ = patch(t4, '_items.add("……")', '_items.add(pickFallback())', '针4b2 占位替换(双引号版)')
if ok1 or ok2: save(P4, t4); done += (ok1 and ok2) and 1 or 1

print(f'\n===== 完成 {done} 针；SKIP 的针请把 inspect_p3.py 输出贴回，我来精修 =====')
