# -*- coding: utf-8 -*-
"""P3 收尾：针C错字 / 针D前端话术池 / 针F侦察(affinity显示处) / script.json全文（供针E扩容）"""
import io, os
BASE = r'C:\Users\ghfan\tongluren'

# ── 针C：script.json 错字（真实路径）──
P_JSON = os.path.join(BASE, 'backend', 'app', 'data', 'script.json')
t = io.open(P_JSON, encoding='utf-8-sig').read()
n = t.count('帐囧')
if n:
    io.open(P_JSON, 'w', encoding='utf-8', newline='').write(t.replace('帐囧', '帐篷'))
    print(f'[OK] 针C：帐囧→帐篷 ×{n}')
else:
    print('[SKIP] 针C：无帐囧')

# ── 针D：read_page.dart 话术池（真实路径 pages/）──
P_DART = os.path.join(BASE, 'frontend', 'lib', 'pages', 'read_page.dart')
td = io.open(P_DART, encoding='utf-8').read()
POOL = '''
// P3: LLM失败兜底话术池
const List<String> kFallbackLines = [
  '（信号断续，她的声音隔着风传得很远）山里信号不好，刚才没听清——你再说一遍？',
  '（她发出半条消息又撤回，片刻后补上）……风太大了，信号被吹跑了。',
  '（隔了一会儿，页面才刷新出来）山里没信号，刚才掉线了。你刚说到哪了？',
];
String pickFallback() => kFallbackLines[DateTime.now().millisecondsSinceEpoch % kFallbackLines.length];
'''
if 'kFallbackLines' in td:
    print('[SKIP] 针D：已应用')
else:
    anchor = "import 'package:flutter/material.dart';"
    if anchor in td:
        td = td.replace(anchor, anchor + POOL, 1); print('[OK] 针Da：话术池注入')
    for old in ["_items.add('……')", '_items.add("……")', "add('……')", 'add("……")']:
        if old in td:
            td = td.replace(old, old.split('(')[0] + '(pickFallback())', 1)
            print(f'[OK] 针Db：占位替换 ({old})'); break
    else:
        print('[!!] 针Db：占位锚点未命中——下面打印 catch 上下文供精修')
        for i, l in enumerate(td.splitlines()):
            if 'catch' in l or "'……'" in l or '……' in l:
                for j in range(max(0, i-2), min(i+3, len(td.splitlines()))):
                    print(f'{j+1:4}: {td.splitlines()[j]}')
                print('---')
    io.open(P_DART, 'w', encoding='utf-8', newline='').write(td)

# ── 针F侦察：affinity 在 read_page 的显示位置 ──
print('--- read_page 中 affinity/好感 相关行 ---')
for i, l in enumerate(td.splitlines()):
    if 'affinity' in l.lower() or '好感' in l:
        print(f'{i+1:4}: {l.strip()[:110]}')

# ── 针E侦察：script.json 全文（扩容 choices 用）──
print('--- script.json 全文 ---')
print(io.open(P_JSON, encoding='utf-8-sig').read())
