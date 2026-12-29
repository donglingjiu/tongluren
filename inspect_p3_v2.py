# -*- coding: utf-8 -*-
import io, os, glob
B = r'C:\Users\ghfan\tongluren'
print('--- script.json 定位 ---')
for p in glob.glob(os.path.join(B, '**', 'script*.json'), recursive=True):
    print(' ', p, os.path.getsize(p))
print('--- dart 文件清单 ---')
for p in glob.glob(os.path.join(B, '**', '*.dart'), recursive=True):
    if '\\.dart_tool\\' not in p: print(' ', p)
print('--- services 目录 ---')
sd = os.path.join(B, 'backend', 'app', 'services')
for f in os.listdir(sd): print(' ', f)
print('--- chat_service L40-100（调度+script加载） ---')
L = io.open(os.path.join(sd, 'chat_service.py'), encoding='utf-8').read().splitlines()
for i in range(39, 100):
    if i < len(L): print(f'{i+1:4}: {L[i]}')
print('--- chat_service L125-165（尾部+双推进点） ---')
for i in range(124, min(165, len(L))):
    print(f'{i+1:4}: {L[i]}')
