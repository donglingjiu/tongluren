# -*- coding: utf-8 -*-
"""fix_turns_race v2：修正缩进锚（if/except 体内 8 空格）+ 逐锚自证"""
import io, shutil

P = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(P, P + '.bak_race')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

I4 = '    '    # 函数体一级缩进
I8 = '        '  # if / except / try 体内二级缩进

def patch(text, name, old, new):
    if old in text:
        print('[OK]', name)
        return text.replace(old, new, 1)
    print('----', name, '未命中，疑似区域 repr 如下 ----')
    for i, line in enumerate(text.splitlines(), 1):
        if 'total_turns' in line or 'def _director' in line or 'role="scene"' in line or 'except Exception' in line:
            print(f'L{i}: {line!r}')
    raise AssertionError(name)

# 锚1（4空格）：入口 turns+=1 与 user 同事务原子推进
t = patch(t, '锚1：入口原子推进',
    I4 + 'db.add(Message(conversation_id=conv.id, role="user", content=content))\n' + I4 + 'db.commit()',
    I4 + 'db.add(Message(conversation_id=conv.id, role="user", content=content))\n'
    + I4 + 'conv.total_turns += 1  # 回合入口原子推进：并发请求读到的必是新值\n' + I4 + 'db.commit()')

# 锚2（4空格）：_director 语义改为“当前回合 = 推进后 turns - 1”
t = patch(t, '锚2：_director t-1',
    'def _director(conv) -> dict:\n' + I4 + 'eps = _data.get("episodes", [])\n' + I4 + 'rpe = _data.get("_rpe", 3)\n' + I4 + 't = conv.total_turns',
    'def _director(conv) -> dict:\n' + I4 + 'eps = _data.get("episodes", [])\n' + I4 + 'rpe = _data.get("_rpe", 3)\n' + I4 + 't = conv.total_turns - 1')

# 锚3（8空格）：narration 分支删 +1
t = patch(t, '锚3：narration 删 +1',
    I8 + 'db.add(Message(conversation_id=conv.id, role="scene", content=reply))\n'
    + I8 + 'conv.total_turns += 1\n' + I8 + 'db.commit()',
    I8 + 'db.add(Message(conversation_id=conv.id, role="scene", content=reply))\n' + I8 + 'db.commit()')

# 锚4（8空格）：LLM 异常分支删 +1
t = patch(t, '锚4：except 删 +1',
    I4 + 'except Exception:\n' + I8 + 'conv.total_turns += 1\n' + I8 + 'db.commit()\n' + I8 + 'raise',
    I4 + 'except Exception:\n' + I8 + 'db.commit()\n' + I8 + 'raise')

# 锚5（8空格开头）：line 成功分支删 +1
t = patch(t, '锚5：line 删 +1',
    I8 + 'conv.total_turns += 1\n\n' + I4 + '# 5. 周期性沉淀',
    I4 + '# 5. 周期性沉淀')

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 五锚全部落盘（备份 .bak_race）。重启 uvicorn 生效。')
