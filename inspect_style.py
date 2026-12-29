# -*- coding: utf-8 -*-
"""inspect_style：风格复活判定——style_service 全文 + 提取链 + interval + MemoryEntry 模型"""
import io, sqlite3
BASE = r'C:\Users\ghfan\tongluren\backend'

lines = io.open(BASE + r'\app\services\style_service.py', encoding='utf-8').read().splitlines()
print(f'===== style_service.py 共 {len(lines)} 行 =====')
for i, l in enumerate(lines, 1):
    print(f'{i}: {l}')

cs = io.open(BASE + r'\app\services\chat_service.py', encoding='utf-8').read().splitlines()
print('===== style 提取链（L176-192） =====')
for j in range(175, min(192, len(cs))):
    print(f'{j+1}: {cs[j]}')

cfg = io.open(BASE + r'\app\config.py', encoding='utf-8').read().splitlines()
print('===== config.py style 相关 =====')
for i, l in enumerate(cfg, 1):
    if 'style' in l.lower():
        print(f'L{i}: {l}')

print('===== MemoryEntry 模型定义（核 character_id） =====')
mdl = io.open(BASE + r'\app\models.py', encoding='utf-8').read().splitlines()
for i, l in enumerate(mdl, 1):
    if 'class MemoryEntry' in l:
        for j in range(i-1, min(i+14, len(mdl))):
            print(f'{j+1}: {mdl[j]}')
        break

con = sqlite3.connect(BASE + r'\tongluren.db')
print('===== style_cards schema =====')
print(con.execute("SELECT sql FROM sqlite_master WHERE name='style_cards'").fetchone()[0])
print('行数:', con.execute('SELECT COUNT(*) FROM style_cards').fetchone()[0])
