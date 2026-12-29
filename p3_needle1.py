# -*- coding: utf-8 -*-
"""p3_needle1：Phase 3 批量针第一发
① 根因B终修（toc传scene / initState接Map / _load读章级scene / 后端回合scene从章级取+SCENE_ANCHOR点火）
② 【】导渍提示拆分独立行
③ Flask no-cache 响应头（304绝后患）
④ bg映射确认（camp.jpg/night.jpg 已实存——不改动）
⑤ 拷贝指令见脚本尾部输出
"""
import io, re, shutil, os

ROOT = r'C:\Users\ghfan\tongluren'
report = []

def fix(path, ops):
    p = os.path.join(ROOT, path)
    shutil.copy(p, p + '.bak_p3')
    t = io.open(p, encoding='utf-8').read()
    ok, skip = 0, 0
    for name, old, new in ops:
        if old in t:
            t = t.replace(old, new, 1)
            ok += 1
            report.append(f'[OK]   {path} :: {name}')
        else:
            skip += 1
            report.append(f'[SKIP] {path} :: {name} — 锚未命中')
            # 自动打印现场：取锚前8个字符做模糊定位
            key = old[:12].replace('\\', '')
            i = t.find(key)
            if i >= 0:
                report.append('       现场片段 >>> ' + t[max(0,i-80):i+160].replace('\n', ' | ')[:280])
    io.open(p, 'w', encoding='utf-8').write(t)
    return ok, skip

# ═══════════ ①a read_page：initState 兼容 Map{id,scene} ═══════════
r1 = fix(r'frontend\lib\pages\read_page.dart', [
    ('initState接Map',
     'if (arg is int) _chapter = arg;',
     "if (arg is int) {\n"
     "        _chapter = arg;\n"
     "      } else if (arg is Map) {\n"
     "        _chapter = (arg['id'] as num?)?.toInt() ?? 1;\n"
     "        final s0 = arg['scene']?.toString() ?? '';\n"
     "        if (s0.isNotEmpty) _bgScene = s0;\n"
     "      }"),
])

# ═══════════ ①b read_page：_load 读 ep 顶层章级 scene ═══════════
r2 = fix(r'frontend\lib\pages\read_page.dart', [
    ('_load读章级scene',
     'for (final e in items.reversed) {',
     "final _epScene = _pick(d, ['scene'], '');\n"
     "        if (_epScene.isNotEmpty) _bgScene = _epScene; // P3-1b 章级scene优先（lines级保留兜底）\n"
     "        for (final e in items.reversed) {"),
])

# ═══════════ ② read_page：【】拆分独立行（reply 清洗） ═══════════
r3 = fix(r'frontend\lib\pages\read_page.dart', [
    ('【】拆分',
     "final reply = _pick(d, ['reply'], _fbNext()).toString();",
     "final reply0 = _pick(d, ['reply'], _fbNext()).toString();\n"
     "      // P3-2: 【】导演提示拆出独立行\n"
     "      final _acts = RegExp('【[^】]*】').allMatches(reply0).map((m) => m.group(0)!).toList();\n"
     "      final reply = _acts.isEmpty ? reply0 : reply0.replaceAll(RegExp('【[^】]*】'), '').trim();\n"
     "      for (final a in _acts) {\n"
     "        _items.add({'type': 'act', 'text': a});\n"
     "      }"),
])

# ═══════════ ①c toc：_open 传 Map{id,scene} ═══════════
r4 = fix(r'frontend\lib\pages\book_toc_page.dart', [
    ('_open传scene',
     "pushNamed('/read', arguments: id);",
     "pushNamed('/read', arguments: {'id': id, 'scene': scene});"),
])

# ═══════════ ③ api.py：no-cache 响应头 ═══════════
r5 = fix(r'backend\app\api.py', [
    ('no-cache头',
     'app = Flask(__name__, static_folder=None)',
     "app = Flask(__name__, static_folder=None)\n"
     "\n"
     "# P3-3: web 产物一律 no-cache（304 陈旧绝后患）\n"
     "@app.after_request\n"
     "def _p3_nocache(resp):\n"
     "    resp.headers['Cache-Control'] = 'no-cache, must-revalidate'\n"
     "    return resp"),
])

# ═══════════ ①d chat_service：回合 scene 从章级取（SCENE_ANCHOR 点火） ═══════════
p = os.path.join(ROOT, r'backend\app\services\chat_service.py')
shutil.copy(p, p + '.bak_p3')
t = io.open(p, encoding='utf-8').read()
i = t.find('_round.get("scene"')
if i >= 0:
    report.append('[CTX]  chat_service scene 现场 >>> ' + t[max(0,i-200):i+120].replace('\n', ' | ')[:340])
OLD6 = 'scene = _round.get("scene", "city")'
if OLD6 in t:
    t = t.replace(OLD6, 'scene = _chapter_scene(_rid_of(_round))  # P3-1d 章级scene（SCENE_ANCHOR随之点火）', 1)
    report.append('[OK]   chat_service :: 回合scene从章级取')
else:
    report.append('[SKIP] chat_service :: 回合scene — 锚未命中（现场已打印，贴回即精准落针）')
HELPER = '''

# ═══ P3-1d: 章级 scene 推导（episodes[].scene — SCENE_ANCHOR 数据源修复）═══
try:
    import os as _os, io as _io, json as _json
except Exception:
    pass

_CHAPTER_SCENES = None

def _rid_of(r):
    """回合对象里探测轮次id（兼容 id/n/round/rid 字段名）"""
    if isinstance(r, dict):
        for k in ('id', 'n', 'round', 'rid'):
            v = r.get(k)
            if isinstance(v, int):
                return v
    return 0

def _chapter_scene(rid):
    global _CHAPTER_SCENES
    try:
        if _CHAPTER_SCENES is None:
            _p = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'data', 'script.json')
            _d = _json.load(_io.open(_p, encoding='utf-8'))
            _CHAPTER_SCENES = {int(e.get('id', 0)): (e.get('scene') or 'city') for e in _d.get('episodes', [])}
        return _CHAPTER_SCENES.get(int(rid) // 3 + 1, 'city')
    except Exception:
        return 'city'
'''
if not t.rstrip().endswith('_chapter_scene') and 'def _chapter_scene' not in t:
    t = t.rstrip() + HELPER
    report.append('[OK]   chat_service :: _chapter_scene/_rid_of 助手追加（模块级，带缓存）')
io.open(p, 'w', encoding='utf-8').write(t)

# ═══════════ 汇总 ═══════════
print('═════════ 第一发落针报告 ═════════')
for line in report:
    print(line)
okall = sum(1 for x in report if x.startswith('[OK]'))
skipall = sum(1 for x in report if x.startswith('[SKIP]'))
print(f'\n合计：{okall} 落 / {skipall} 跳（跳针现场已打印，贴回即补）')
print('备份：所有改动文件同目录 .bak_p3')
print('''
═════════ 下一步三连（复制执行）═════════
1) 重编译：
   cd C:\\Users\\ghfan\\tongluren\\frontend ; flutter build web
2) 全量同步产物（AssetManifest 五图版上线）：
   Remove-Item -Recurse -Force C:\\Users\\ghfan\\tongluren\\backend\\app\\web ; Copy-Item -Recurse C:\\Users\\ghfan\\tongluren\\frontend\\build\\web C:\\Users\\ghfan\\tongluren\\backend\\app\\web
3) 重启后端（uvicorn/Flask 进程 Ctrl+C 后重跑），浏览器硬刷新（Ctrl+F5）''')
