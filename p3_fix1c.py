# -*- coding: utf-8 -*-
"""p3_fix1c：①d作用域修复（epScene外层声明+try内赋值） ③no-cache改挂首个路由装饰器前"""
import io, re, shutil, os
rep = []

# ═══ ① read_page：epScene 作用域修复（照抄 items 的既有模式）═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_p3c')
t = io.open(p, encoding='utf-8').read()

OLD1 = "    List<Map<String, dynamic>> items = [];\n"
NEW1 = ("    List<Map<String, dynamic>> items = [];\n"
        "    String epScene = ''; // P3-1c 章级scene（try内赋值，setState外用）\n")
OLD2 = "    _chapterTitle = _pick(d, ['title'], _chapterTitle);\n"
NEW2 = ("    _chapterTitle = _pick(d, ['title'], _chapterTitle);\n"
        "    epScene = (_pick(d, ['scene'], '') ?? '').toString(); // P3-1c\n")
OLD3 = "final _epScene = _pick(d, ['scene'], ''); "
OLD4 = "if (_epScene.isNotEmpty) _bgScene = _epScene; // P3-1b 章级scene优先（lines级保留兜底）"
NEW4 = "if (epScene.isNotEmpty) _bgScene = epScene; // P3-1c 章级scene"

for name, old, new in [
    ('外层声明 epScene', OLD1, NEW1),
    ('try内赋值 epScene', OLD2, NEW2),
    ('删除越界 _pick(d,...)', OLD3, ''),
    ('setState改用 epScene', OLD4, NEW4),
]:
    if old in t:
        t = t.replace(old, new, 1)
        rep.append(f'[OK]   ①{name}')
    else:
        rep.append(f'[SKIP] ①{name} — 锚未命中')
io.open(p, 'w', encoding='utf-8').write(t)

# ═══ ③ api.py no-cache（挂首个路由装饰器前——不依赖装配行形态）═══
p = r'C:\Users\ghfan\tongluren\backend\app\api.py'
shutil.copy(p, p + '.bak_p3c')
t = io.open(p, encoding='utf-8').read()
if '_p3_nocache' in t:
    rep.append('[SKIP] ③no-cache：已存在')
else:
    m = re.search(r'@app\.route|@cross_origin', t)
    if m:
        BLOCK = ("# P3-3: web 产物一律 no-cache（304 陈旧绝后患）\n"
                 "@app.after_request\n"
                 "def _p3_nocache(resp):\n"
                 "    resp.headers['Cache-Control'] = 'no-cache, must-revalidate'\n"
                 "    return resp\n\n")
        t = t[:m.start()] + BLOCK + t[m.start():]
        rep.append(f'[OK]   ③no-cache：挂于首个路由装饰器（{m.group(0)}）前')
    else:
        rep.append('[SKIP] ③：api.py 无 @app.route——可能用 Blueprint/工厂，贴 api.py 头 60 行')
io.open(p, 'w', encoding='utf-8').write(t)

print('===== 修复报告 =====')
for x in rep: print(x)
print('\n备份 *.bak_p3c | 下一步：build → 同步 → 重启 → Ctrl+F5')
