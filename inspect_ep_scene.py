# -*- coding: utf-8 -*-
"""inspect_ep_scene：进章初始化段 + script/ep API 前后端结构"""
import io, re, glob, os
BE = r'C:\Users\ghfan\tongluren\backend'
FE = r'C:\Users\ghfan\tongluren\frontend\lib'

# ① read_page 进章初始化（initState/历史加载/L36 上下文）
rp = io.open(FE + r'\pages\read_page.dart', encoding='utf-8').read().splitlines()
print('===== ① read_page L30-100（初始值+加载段） =====')
for j in range(29, min(100, len(rp))):
    print(f'{j+1}: {rp[j]}')

# ② 后端 script/ep 路由（返回结构里有没有 scene）
print('===== ② 后端 script/ep 路由 =====')
for f in glob.glob(BE + r'\app\**\*.py', recursive=True):
    lines = io.open(f, encoding='utf-8').read().splitlines()
    for i, l in enumerate(lines, 1):
        if 'script/ep' in l or 'script/meta' in l:
            for j in range(max(0, i-2), min(i+14, len(lines))):
                print(f'{os.path.basename(f)} {j+1}: {lines[j]}')
            print('---')

# ③ 前端 script service（ep 调用与响应字段）
print('===== ③ 前端 script 服务调用 =====')
for f in glob.glob(FE + r'\**\*.dart', recursive=True):
    t = io.open(f, encoding='utf-8').read()
    if 'script/ep' in t or 'script/meta' in t:
        lines = t.splitlines()
        for i, l in enumerate(lines, 1):
            if 'script/ep' in l or 'script/meta' in l or 'scene' in l.lower():
                print(f'{os.path.basename(f)} L{i}: {l.strip()[:110]}')
