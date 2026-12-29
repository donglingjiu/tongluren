# -*- coding: utf-8 -*-
import io, os, importlib.util
B = r'C:\Users\ghfan\tongluren\backend\app'
print('=== llm_client.py 全文 ===')
p = os.path.join(B, 'services', 'llm_client.py')
print(io.open(p, encoding='utf-8').read())
print('=== config.py 全文 ===')
print(io.open(os.path.join(B, 'config.py'), encoding='utf-8').read())
print('=== .env 的 LLM 行 ===')
for name in ['.env', '.env.local']:
    fp = os.path.join(r'C:\Users\ghfan\tongluren\backend', name)
    if os.path.exists(fp):
        for l in io.open(fp, encoding='utf-8').read().splitlines():
            if 'LLM' in l.upper() or 'MODEL' in l.upper() or 'KEY' in l.upper():
                print(f'{name}: {l[:60]}...' if 'KEY' in l.upper() else f'{name}: {l}')
print('=== httpx 可用性 ===', bool(importlib.util.find_spec('httpx')))
print('=== chat_service 调用点 ===')
cs = io.open(os.path.join(B, 'services', 'chat_service.py'), encoding='utf-8').read()
for i, l in enumerate(cs.splitlines(), 1):
    if 'llm' in l.lower() and 'import' in l.lower() or 'await llm' in l:
        print(f'{i}: {l.strip()[:100]}')
