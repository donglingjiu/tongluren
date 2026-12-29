# -*- coding: utf-8 -*-
"""inspect_memory2：_assemble_system_prompt / 记忆质检 / settings 三值 / style_prompt 来源"""
import io, re, sqlite3
BASE = r'C:\Users\ghfan\tongluren\backend'

lines = io.open(BASE + r'\app\services\chat_service.py', encoding='utf-8').read().splitlines()
print('===== _assemble_system_prompt 全文 =====')
for i, l in enumerate(lines, 1):
    if 'def _assemble_system_prompt' in l:
        for j in range(i-1, min(i+45, len(lines))):
            print(f'{j+1}: {lines[j]}')
        break
print('===== 沉淀触发段（L165-176） =====')
for j in range(164, 176):
    print(f'{j+1}: {lines[j]}')
print('===== style_prompt 赋值行 =====')
for i, l in enumerate(lines, 1):
    if 'style_prompt' in l and '=' in l and '==' not in l:
        print(f'L{i}: {l}')

print('===== config.py 相关设置 =====')
cfg = io.open(BASE + r'\app\config.py', encoding='utf-8').read().splitlines()
for i, l in enumerate(cfg, 1):
    if re.search(r'memory_summary_interval|context_window|emb_key', l):
        print(f'L{i}: {l}')

con = sqlite3.connect(BASE + r'\tongluren.db')
cur = con.cursor()
print('===== memory_entries 4 行内容质检 =====')
for r in cur.execute("SELECT id, kind, importance, content, embedding IS NOT NULL, created_at FROM memory_entries ORDER BY id").fetchall():
    has_vec = '有向量' if r[4] else '无向量(走关键词)'
    print(f'#{r[0]} [{r[1]}] imp={r[2]} {has_vec} | {r[3]} | {r[5]}')
