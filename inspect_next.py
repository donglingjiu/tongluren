# -*- coding: utf-8 -*-
"""inspect_next：话术池轮换 + 剧本衔接 + 修复后代码验证"""
import io, json, re, os
BASE = r'C:\Users\ghfan\tongluren'

# ── ① 话术池：kFallbackLines + pickFallback ──
P_DART = BASE + r'\frontend\lib\pages\read_page.dart'
t = io.open(P_DART, encoding='utf-8').read()
lines = t.splitlines()
hit = False
for kw in ('kFallbackLines', 'pickFallback'):
    for i, l in enumerate(lines):
        if kw in l:
            hit = True
            print(f'----- {kw} @ L{i+1} -----')
            for j in range(max(0, i-2), min(i+18, len(lines))):
                print(f'{j+1}: {lines[j]}')
            break
if not hit:
    print('>> read_page.dart 未命中，全 lib 搜索…')
    for root, _, files in os.walk(BASE + r'\frontend\lib'):
        for f in files:
            if f.endswith('.dart'):
                fp = os.path.join(root, f)
                if 'pickFallback' in io.open(fp, encoding='utf-8').read():
                    print('>> 命中文件:', fp)

# ── ② script.json：EP1 / EP3 原文 ──
data = json.loads(io.open(BASE + r'\backend\app\data\script.json', encoding='utf-8-sig').read())
eps = data.get('episodes', [])
print('===== episodes 概览 =====')
for i, ep in enumerate(eps):
    print(f'EP{i}: title={ep.get("title")!r} rounds_keys={sorted(ep.get("rounds", {}).keys())}')
for idx in (0, 2):
    if idx < len(eps):
        print(f'===== EP{idx} rounds 全文 =====')
        for k in sorted(eps[idx].get('rounds', {}).keys(), key=lambda x: int(x)):
            r = eps[idx]['rounds'][k]
            ch = [c.get('text') for c in (r.get('choices') or [])]
            print(f'[{k}] {r.get("type")} | {r.get("text")!r} | choices={ch}')

# ── ③ chat_service.py 修复终验 ──
cs = io.open(BASE + r'\backend\app\services\chat_service.py', encoding='utf-8').read()
lines = cs.splitlines()
print('===== 入口（L109-118） =====')
for i in range(108, 118): print(f'{i+1}: {lines[i]}')
print('===== _director 开头（L43-50） =====')
for i in range(42, 50): print(f'{i+1}: {lines[i]}')
print('===== LLM except 块 =====')
for i, l in enumerate(lines):
    if 'except Exception:' in l and i + 1 < len(lines) and 'db.commit()' in lines[i + 1]:
        for j in range(max(0, i-4), min(i+9, len(lines))):
            print(f'{j+1}: {lines[j]}')
        break
