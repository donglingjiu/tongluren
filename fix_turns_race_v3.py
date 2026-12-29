# -*- coding: utf-8 -*-
"""fix_turns_race v3：锚1-4 同 v2 + 锚5 改行级处理（对空行空格/注释措辞免疫）"""
import io, shutil
P = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(P, P + '.bak_race')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')
I4, I8 = '    ', '        '

def patch(text, name, old, new):
    assert old in text, name + ' 未命中'
    print('[OK]', name)
    return text.replace(old, new, 1)

t = patch(t, '锚1：入口原子推进',
    I4 + 'db.add(Message(conversation_id=conv.id, role="user", content=content))\n' + I4 + 'db.commit()',
    I4 + 'db.add(Message(conversation_id=conv.id, role="user", content=content))\n'
    + I4 + 'conv.total_turns += 1  # 回合入口原子推进：并发请求读到的必是新值\n' + I4 + 'db.commit()')

t = patch(t, '锚2：_director t-1',
    'def _director(conv) -> dict:\n' + I4 + 'eps = _data.get("episodes", [])\n'
    + I4 + 'rpe = _data.get("_rpe", 3)\n' + I4 + 't = conv.total_turns',
    'def _director(conv) -> dict:\n' + I4 + 'eps = _data.get("episodes", [])\n'
    + I4 + 'rpe = _data.get("_rpe", 3)\n' + I4 + 't = conv.total_turns - 1')

t = patch(t, '锚3：narration 删 +1',
    I8 + 'db.add(Message(conversation_id=conv.id, role="scene", content=reply))\n'
    + I8 + 'conv.total_turns += 1\n' + I8 + 'db.commit()',
    I8 + 'db.add(Message(conversation_id=conv.id, role="scene", content=reply))\n' + I8 + 'db.commit()')

t = patch(t, '锚4：except 删 +1',
    I4 + 'except Exception:\n' + I8 + 'conv.total_turns += 1\n' + I8 + 'db.commit()\n' + I8 + 'raise',
    I4 + 'except Exception:\n' + I8 + 'db.commit()\n' + I8 + 'raise')

# 锚5 v3：行级删除裸行 +1（锚1-4 处理后全文件唯一）
lines = t.split('\n')
hits = [i for i, ln in enumerate(lines) if ln.strip() == 'conv.total_turns += 1']
assert len(hits) == 1, f'锚5：期望唯一裸行，实际 {len(hits)} 处: {[lines[i] for i in hits]}'
del lines[hits[0]]
print('[OK] 锚5：line 分支裸行 +1 已删（行级）')
t = '\n'.join(lines)

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 五锚全部落盘（备份 .bak_race）。重启 uvicorn 生效。')
