# -*- coding: utf-8 -*-
"""fix_turns_race：回合推进前置（原子化）——消灭 narration 重复竞态"""
import io, shutil

P = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(P, P + '.bak_race')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

# 锚1：L111-112 入口——turns 与 user 同事务原子推进
OLD1 = 'db.add(Message(conversation_id=conv.id, role="user", content=content))\n    db.commit()'
NEW1 = 'db.add(Message(conversation_id=conv.id, role="user", content=content))\n    conv.total_turns += 1  # 回合在入口原子推进：并发请求读到的必是新值，narration 不会重复消费\n    db.commit()'
assert OLD1 in t, '锚1 未命中'
t = t.replace(OLD1, NEW1, 1); print('[OK] 锚1：入口 turns+=1 与 user 同 commit')

# 锚2：_director 的 t 语义改为"当前回合 = 推进后 turns - 1"
OLD2 = 'def _director(conv) -> dict:\n    eps = _data.get("episodes", [])\n    rpe = _data.get("_rpe", 3)\n    t = conv.total_turns'
NEW2 = 'def _director(conv) -> dict:\n    eps = _data.get("episodes", [])\n    rpe = _data.get("_rpe", 3)\n    t = conv.total_turns - 1'
assert OLD2 in t, '锚2 未命中'
t = t.replace(OLD2, NEW2, 1); print('[OK] 锚2：_director t=turns-1（推进后语义）')

# 锚3：narration 分支删 +1
OLD3 = 'db.add(Message(conversation_id=conv.id, role="scene", content=reply))\n    conv.total_turns += 1\n    db.commit()'
NEW3 = 'db.add(Message(conversation_id=conv.id, role="scene", content=reply))\n    db.commit()'
assert OLD3 in t, '锚3 未命中'
t = t.replace(OLD3, NEW3, 1); print('[OK] 锚3：narration 分支 +1 移除')

# 锚4：LLM 异常分支删 +1（回合已在入口消费，失败不再二次烧）
OLD4 = 'except Exception:\n    conv.total_turns += 1\n    db.commit()\n    raise'
NEW4 = 'except Exception:\n    db.commit()\n    raise'
assert OLD4 in t, '锚4 未命中'
t = t.replace(OLD4, NEW4, 1); print('[OK] 锚4：异常分支 +1 移除')

# 锚5：line 成功分支删 +1
OLD5 = 'conv.total_turns += 1\n\n    # 5. 周期性沉淀'
NEW5 = '\n    # 5. 周期性沉淀'
assert OLD5 in t, '锚5 未命中'
t = t.replace(OLD5, NEW5, 1); print('[OK] 锚5：line 分支 +1 移除')

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 五锚全部落盘（备份 .bak_race）。重启 uvicorn 生效。')
