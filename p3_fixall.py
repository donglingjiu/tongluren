# -*- coding: utf-8 -*-
"""p3_fixall：①1b变量自愈（自动探测真实响应变量名）②【】真锚版 ③no-cache正则版 ④chat_service return内联scene全替换"""
import io, re, shutil, os
rep = []

# ═══ ① 1b 变量自愈（read_page）═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_p3b')
t = io.open(p, encoding='utf-8').read()
lines = t.splitlines()
i91 = next((k for k, l in enumerate(lines) if "_pick(d, ['scene']" in l), -1)
print('===== read_page 现场（炸点前后） =====')
if i91 >= 0:
    for k in range(max(0, i91-35), min(len(lines), i91+15)):
        print(f'{k+1:4d}| {lines[k]}')
head = t[:t.find("_pick(d, ['scene']")]
cands = re.findall(r'final\s+([A-Za-z_]\w*)\s*=\s*(?:json\.decode|_dec)\s*\(', head)
print('\n解码赋值候选（自上而下）:', cands)
if cands:
    var = cands[-1]
    if var != 'd':
        t = t.replace("_pick(d, ['scene'], '')", f"_pick({var}, ['scene'], '')", 1)
        rep.append(f'[OK] ①1b自愈：响应变量实为 {var} → _pick({var}, ...)')
    else:
        rep.append('[SKIP] ①：变量确为 d——现场已打印待判')
else:
    rep.append('[SKIP] ①：未找到解码赋值——现场已打印待判')

# ═══ ② 【】拆分（真锚版——_fbNext() 无 .toString()）═══
OLD2 = "final reply = _pick(d, ['reply'], _fbNext());"
NEW2 = ("final reply0 = _pick(d, ['reply'], _fbNext()).toString();\n"
        "      // P3-2: 【】导演提示拆出独立行\n"
        "      final _acts = RegExp('【[^】]*】').allMatches(reply0).map((m) => m.group(0)!).toList();\n"
        "      final reply = _acts.isEmpty ? reply0 : reply0.replaceAll(RegExp('【[^】]*】'), '').trim();\n"
        "      for (final a in _acts) {\n"
        "        _items.add({'type': 'act', 'text': a});\n"
        "      }")
if OLD2 in t:
    t = t.replace(OLD2, NEW2, 1)
    rep.append('[OK] ②【】拆分：真锚命中')
else:
    i = t.find('_fbNext()')
    rep.append('[SKIP] ②锚未命中' + (' >>> ' + t[max(0,i-120):i+160].replace('\n',' | ')[:300] if i >= 0 else ''))

# ═══ ③ api.py no-cache（正则版——不依赖装配行写法）═══
p = r'C:\Users\ghfan\tongluren\backend\app\api.py'
shutil.copy(p, p + '.bak_p3b')
t = io.open(p, encoding='utf-8').read()
if '_p3_nocache' not in t:
    m = re.search(r'app\s*=\s*Flask\([^)]*\)', t)
    if m:
        BLOCK = ("\n\n# P3-3: web 产物一律 no-cache（304 陈旧绝后患）\n"
                 "@app.after_request\ndef _p3_nocache(resp):\n"
                 "    resp.headers['Cache-Control'] = 'no-cache, must-revalidate'\n"
                 "    return resp\n")
        t = t[:m.end()] + BLOCK + t[m.end():]
        rep.append(f'[OK] ③no-cache：插入于 `{m.group(0)}` 行后')
    else:
        rep.append('[SKIP] ③：未找到 Flask 装配行——贴 api.py 头 60 行')
else:
    rep.append('[SKIP] ③：已存在')
io.open(p, 'w', encoding='utf-8').write(t)

# ═══ ④ chat_service：return 内联 scene 全替换（不限次数）═══
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(p, p + '.bak_p3b')
t = io.open(p, encoding='utf-8').read()
n = t.count('"scene": _round.get("scene", "city")')
if n:
    t = t.replace('"scene": _round.get("scene", "city")',
                  '"scene": _chapter_scene(_rid_of(_round))')
    rep.append(f'[OK] ④return内联scene：{n} 处全替换')
else:
    rep.append('[SKIP] ④：无内联残留')
io.open(p, 'w', encoding='utf-8').write(t)

print('\n===== 补针报告 =====')
for x in rep: print(x)
print('\n备份：*.bak_p3b | 下一步：flutter build web → 同步 backend/app/web → 重启后端 → Ctrl+F5')
