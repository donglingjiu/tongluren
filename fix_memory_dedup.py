# -*- coding: utf-8 -*-
"""fix_memory_dedup：add_memory 前向量查重——防周期沉淀撞车重复"""
import io, shutil
P = r'C:\Users\ghfan\tongluren\backend\app\services\memory_service.py'
shutil.copy(P, P + '.bak_dedup')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

def patch(text, name, old, new):
    assert old in text, name + ' 未命中'
    print('[OK]', name)
    return text.replace(old, new, 1)

# 锚1：emb 行后插入查重块
t = patch(t, '锚1：emb 后插入向量查重',
    '    emb = await llm.embed([content])\n',
    '    emb = await llm.embed([content])\n'
    '    if emb:  # 查重：与库内记忆余弦相似度过高则跳过（防周期沉淀覆盖同段剧情）\n'
    '        _rows = db.query(MemoryEntry).filter(MemoryEntry.user_id == user_id).order_by(MemoryEntry.created_at.desc()).limit(200).all()\n'
    '        for _r in _rows:\n'
    '            if _r.embedding and _cosine(emb[0], _r.embedding) > 0.82:\n'
    '                print(f"[memory] skip dup: {content[:24]}")\n'
    '                return False\n')

# 锚2：db.commit() 后补返回值（调用方可感知是否沉淀成功）
t = patch(t, '锚2：commit 后 return True',
    'embedding=emb[0] if emb else None))\n    db.commit()',
    'embedding=emb[0] if emb else None))\n    db.commit()\n    return True')

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 落盘（备份 .bak_dedup）。重启 uvicorn 生效。')
