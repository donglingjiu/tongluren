# -*- coding: utf-8 -*-
"""p3_patch2：①chat_service scene 残留清零（侦察打印+全量替换） ②read_page _load 剧本行【】拆分"""
import io, re, shutil
rep = []

# ═══ ① chat_service：_round.get("scene" 残留侦察+全替换 ═══
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(p, p + '.bak_sc2')
t = io.open(p, encoding='utf-8').read()
print('===== scene 相关行侦察 =====')
for i, l in enumerate(t.splitlines(), 1):
    if 'scene' in l:
        print(f'{i:4d}| {l.strip()[:120]}')
n = len(re.findall(r"""_round\.get\(\s*['"]scene['"]""", t))
if n:
    t = re.sub(r"""_round\.get\(\s*['"]scene['"]\s*,\s*['"]city['"]\s*\)""",
               '_chapter_scene(_rid_of(_round))', t)
    rep.append(f'[OK] ①scene残留 {n} 处全替换 → _chapter_scene(_rid_of(_round))')
else:
    rep.append('[SKIP] ①无 _round.get(scene 残留')
io.open(p, 'w', encoding='utf-8').write(t)

# ═══ ② read_page：_load 剧本行【】拆分（items 构建后清洗）═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_acts')
t = io.open(p, encoding='utf-8').read()
if 'P3-4' not in t:
    OLD = "items = raw.map((e) => Map<String, dynamic>.from(e as Map)).toList();"
    NEW = (OLD + "\n"
           "    // P3-4: 预写行【】导演提示拆出独立条目（与 LLM 响应路径同规则）\n"
           "    final List<Map<String, dynamic>> _split = [];\n"
           "    for (final e in items) {\n"
           "      final txt = (e['text'] ?? '').toString();\n"
           "      final _acts = RegExp('【[^】]*】').allMatches(txt).map((m) => m.group(0)!).toList();\n"
           "      final _body = _acts.isEmpty ? txt : txt.replaceAll(RegExp('【[^】]*】'), '').trim();\n"
           "      for (final a in _acts) {\n"
           "        _split.add({'type': 'act', 'text': a});\n"
           "      }\n"
           "      if (_body.isNotEmpty) {\n"
           "        final _ne = Map<String, dynamic>.from(e);\n"
           "        _ne['text'] = _body;\n"
           "        _split.add(_ne);\n"
           "      }\n"
           "    }\n"
           "    items = _split;")
    if OLD in t:
        t = t.replace(OLD, NEW, 1)
        rep.append('[OK] ②_load 剧本行【】拆分已挂（items 构建后）')
    else:
        i = t.find('raw.map')
        rep.append('[SKIP] ②锚未命中 ' + (t[max(0,i-80):i+120].replace('\n',' | ') if i>=0 else ''))
else:
    rep.append('[SKIP] ②已存在')
io.open(p, 'w', encoding='utf-8').write(t)

print('\n===== 补针报告 =====')
for x in rep: print(x)
print('\n下一步：flutter build web → 重启后端（P2 直读 build/web，无需拷贝）→ Ctrl+F5')
