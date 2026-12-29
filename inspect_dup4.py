# -*- coding: utf-8 -*-
import io, re
BASE = r'C:\Users\ghfan\tongluren\backend\app'
cs = io.open(BASE + r'\services\chat_service.py', encoding='utf-8').read().splitlines()
print('===== chat_service L105-117（user add 与 commit 时机） =====')
for i in range(104, 117): print(f'{i+1}: {cs[i]}')
print('===== chat_service L148-186（line 分支全文：LLM 调用/异常/摘要/commit） =====')
for i in range(147, 186): print(f'{i+1}: {cs[i]}')
api = io.open(BASE + r'\api.py', encoding='utf-8').read().splitlines()
print('===== api.py 中 send_message 路由全文 =====')
for i, l in enumerate(api, 1):
    if 'send_message' in l or 'def send' in l:
        for j in range(max(0, i-3), min(len(api), i+30)):
            print(f'{j+1}: {api[j]}')
        break
