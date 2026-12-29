# -*- coding: utf-8 -*-
"""p4_fix2：①api.dart 真身侦察 ②MessageIn 加 chapter+端点属性访问 ③主 return 补 chapter 优先"""
import io, os, re, shutil
rep = []

# ═══ ① 侦察 api.dart 真实路径（sendMessage 定义处）═══
LIB = r'C:\Users\ghfan\tongluren\frontend\lib'
hits = []
for root, _, files in os.walk(LIB):
    for f in files:
        if f.endswith('.dart'):
            fp = os.path.join(root, f)
            try:
                s = io.open(fp, encoding='utf-8').read()
                if re.search(r'sendMessage|/messages', s):
                    hits.append(fp)
            except Exception:
                pass
print('[侦察] 含 sendMessage//messages 的 dart 文件：')
for h in hits: print('   ', h)

# ═══ ② api.py：MessageIn 加 chapter 字段 + body.get 改属性访问 ═══
p = r'C:\Users\ghfan\tongluren\backend\app\api.py'
shutil.copy(p, p + '.bak_p4b')
t = io.open(p, encoding='utf-8').read()
m = re.search(r'class\s+(\w+)\s*\(\s*BaseModel\s*\)\s*:\s*\n(\s*)content:\s*str', t)
if m:
    cls, indent = m.group(1), m.group(2)
    if 'chapter' not in t[m.start():m.start()+300]:
        t = t.replace(m.group(0), m.group(0) + f'\n{indent}chapter: int | None = None', 1)
        rep.append(f'[OK] ②a {cls} 模型加 chapter: int | None = None')
else:
    rep.append('[SKIP] ②a BaseModel 未匹配——贴 /messages 端点与模型段')
# body.get("chapter") → body.chapter
if 'body.get("chapter")' in t:
    t = t.replace('chapter=body.get("chapter")', 'chapter=body.chapter', 1)
    rep.append('[OK] ②b 端点改 body.chapter（Pydantic 属性访问——炸弹拆除）')
io.open(p, 'w', encoding='utf-8').write(t)

# ═══ ③ chat_service：主 return 赋值行补 chapter 优先 ═══
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(p, p + '.bak_p4b')
t = io.open(p, encoding='utf-8').read()
OLD = 'scene = _chapter_scene(_rid_of(_round))  # P3-1d'
NEW = ('scene = (_CHAPTER_SCENES.get(chapter) if chapter is not None\n'
       '            else _chapter_scene(_rid_of(_round))) or ""  # P4: chapter优先')
if OLD in t:
    t = t.replace(OLD, NEW, 1)
    rep.append('[OK] ③主 return 赋值行已接 chapter 优先')
elif 'P4: chapter优先' in t:
    rep.append('[SKIP] ③已改')
else:
    m = re.search(r'scene\s*=\s*_chapter_scene\(_rid_of\(_round\)\)', t)
    rep.append('[SKIP] ③赋值行形态差异 >>> ' + (m.group(0) if m else '未找到'))
io.open(p, 'w', encoding='utf-8').write(t)

print('\n===== 报告 =====')
for x in rep: print(x)
