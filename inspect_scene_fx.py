# -*- coding: utf-8 -*-
"""inspect_scene_fx：scene值域 + 萤火可见性 双案并查"""
import io, re, glob, os

BE = r'C:\Users\ghfan\tongluren\backend'
FE = r'C:\Users\ghfan\tongluren\frontend\lib'

# ① 后端全仓 grep scene 字段（谁生成/赋值/返回 scene）
print('===== ① 后端 scene 关键词命中（±4 行上下文） =====')
for f in glob.glob(BE + r'\app\**\*.py', recursive=True):
    lines = io.open(f, encoding='utf-8').read().splitlines()
    for i, l in enumerate(lines, 1):
        if re.search(r"['\"]scene['\"]", l) or 'bg_scene' in l or '_bgMap' in l:
            print(f'--- {os.path.basename(f)} L{i}: {l.strip()[:100]}')
            for j in range(max(0, i-3), min(i+2, len(lines))):
                print(f'    {j+1}: {lines[j][:110]}')

# ② books 剧本 JSON 的 scene 字段（第 3 章配置值）
print('===== ② books/*.json 的 scene 值 =====')
for f in glob.glob(BE + r'\**\*.json', recursive=True):
    t = io.open(f, encoding='utf-8').read()
    hits = re.findall(r'"scene"\s*:\s*"([^"]*)"', t)
    if hits:
        from collections import Counter
        print(f'{os.path.basename(f)}: scene值分布 {dict(Counter(hits))}')

# ③ 前端 read_page：_FxOverlay 插入行 + _bgScene 更新行
print('===== ③ read_page.dart 关键行 =====')
rp = io.open(FE + r'\pages\read_page.dart', encoding='utf-8').read().splitlines()
for i, l in enumerate(rp, 1):
    if '_FxOverlay' in l or '_bgScene' in l or "d['scene']" in l or 'assets/bg' in l:
        print(f'L{i}: {l.strip()[:110]}')

# ④ theme.dart 全文（萤火颜色 = themes[themeIndex.value].ac）
print('===== ④ theme.dart 全文 =====')
th = io.open(FE + r'\theme.dart', encoding='utf-8').read().splitlines()
for i, l in enumerate(th, 1):
    print(f'{i}: {l}')

# ⑤ particles.dart 萤火颜色行（ac 的使用点）
print('===== ⑤ particles.dart 颜色相关行 =====')
pt = io.open(FE + r'\fx\particles.dart', encoding='utf-8').read().splitlines()
for i, l in enumerate(pt, 1):
    if 'ac' in l and ('Color' in l or 'withOpacity' in l or 'paint' in l.lower() or 'c.' in l):
        print(f'L{i}: {l.strip()[:110]}')
