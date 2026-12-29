# -*- coding: utf-8 -*-
"""inspect_memory：记忆双层化开题——memory_service / msgs 拼装 / DB schema / embed 接口"""
import io, os, re, glob, sqlite3
BASE = r'C:\Users\ghfan\tongluren\backend'

# ① services 目录清单
print('===== app/services 目录 =====')
for f in sorted(glob.glob(BASE + r'\app\services\*.py')):
    print(os.path.basename(f))

# ② memory 模块全文（>150 行则截断为签名+前100行）
P_MEM = BASE + r'\app\services\memory_service.py'
if os.path.exists(P_MEM):
    lines = io.open(P_MEM, encoding='utf-8').read().splitlines()
    print(f'===== memory_service.py 共 {len(lines)} 行 =====')
    show = lines if len(lines) <= 150 else lines[:100]
    for i, l in enumerate(show, 1):
        print(f'{i}: {l}')
    if len(lines) > 150:
        print(f'...（截断）后 {len(lines)-100} 行含函数签名：')
        for i, l in enumerate(lines, 1):
            if re.match(r'\s*(async )?def |class ', l):
                print(f'L{i}: {l.strip()}')
else:
    print('>> memory_service.py 不存在，全仓搜含 memory 的文件：')
    for f in glob.glob(BASE + r'\app\**\*.py', recursive=True):
        if 'memory' in io.open(f, encoding='utf-8').read().lower():
            print('>> 命中:', f)

# ③ chat_service.py：memory 相关行 + msgs 拼装段
P_CS = BASE + r'\app\services\chat_service.py'
lines = io.open(P_CS, encoding='utf-8').read().splitlines()
print('===== chat_service.py memory 相关行 =====')
for i, l in enumerate(lines, 1):
    if 'memory' in l.lower():
        print(f'L{i}: {l}')
print('===== msgs 拼装段（每处命中 ±3 行） =====')
for i, l in enumerate(lines, 1):
    if re.search(r'\bmsgs\b', l):
        for j in range(max(0, i-3), min(i+3, len(lines))):
            print(f'{j+1}: {lines[j]}')
        print('-----')

# ④ DB schema 全景
con = sqlite3.connect(BASE + r'\tongluren.db')
cur = con.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print(f'===== 全部表 {tables} =====')
for tb in tables:
    print(f'--- {tb}（{cur.execute(f"SELECT COUNT(*) FROM {tb}").fetchone()[0]} 行） ---')
    print(cur.execute(f"SELECT sql FROM sqlite_master WHERE name='{tb}'").fetchone()[0])

# ⑤ llm_client 接口签名
ll = io.open(BASE + r'\app\services\llm_client.py', encoding='utf-8').read().splitlines()
print('===== llm_client.py 全部签名 =====')
for i, l in enumerate(ll, 1):
    if re.match(r'\s*(async )?def |class ', l):
        print(f'L{i}: {l.strip()}')
