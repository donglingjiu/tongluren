# -*- coding: utf-8 -*-
import io
P = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
lines = io.open(P, encoding='utf-8').read().splitlines()
print('===== _director 全文（L40-72，看两套 t 的分支条件与 ep 选择） =====')
for i in range(39, 72):
    print(f'{i+1}: {lines[i]}')
print('===== send_message 主体（L118-148，narration 分支全文 + line 分支开头） =====')
for i in range(117, 148):
    print(f'{i+1}: {lines[i]}')
