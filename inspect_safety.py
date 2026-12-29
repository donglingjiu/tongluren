# -*- coding: utf-8 -*-
"""inspect_safety：内容安全层开题——全仓搜索 + config 全文 + main 路由 + video_service 速览"""
import io, os, re, glob
BASE = r'C:\Users\ghfan\tongluren\backend\app'

# ① 全仓搜安全相关关键词
print('===== 全仓安全相关搜索 =====')
kws = ['sensitive', 'safe', 'filter', 'block', 'moderation', 'ban', 'censor', '违禁', '敏感', '审核', '安全']
for f in glob.glob(BASE + r'\**\*.py', recursive=True):
    lines = io.open(f, encoding='utf-8').read().splitlines()
    for i, l in enumerate(lines, 1):
        if any(k in l.lower() for k in kws):
            print(f'{os.path.relpath(f, BASE)} L{i}: {l.strip()[:90]}')

# ② config.py 全文（看有无预留安全配置）
print('===== config.py 全文 =====')
for i, l in enumerate(io.open(BASE + r'\config.py', encoding='utf-8').read().splitlines(), 1):
    print(f'{i}: {l}')

# ③ main.py 路由与中间件
print('===== main.py =====')
for i, l in enumerate(io.open(BASE + r'\main.py', encoding='utf-8').read().splitlines(), 1):
    print(f'{i}: {l}')

# ④ models.py User 表（看有无 ban/flag 字段）+ video_service 速览
print('===== models.py User 定义 =====')
mdl = io.open(BASE + r'\models.py', encoding='utf-8').read().splitlines()
for i, l in enumerate(mdl, 1):
    if 'class User' in l:
        for j in range(i-1, min(i+16, len(mdl))):
            print(f'{j+1}: {mdl[j]}')
        break
vs = io.open(BASE + r'\app\services\video_service.py', encoding='utf-8').read().splitlines()
print(f'===== video_service.py 共 {len(vs)} 行（前 30 行速览） =====')
for i, l in enumerate(vs[:30], 1):
    print(f'{i}: {l}')
