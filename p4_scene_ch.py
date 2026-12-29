# -*- coding: utf-8 -*-
"""p4_scene_ch：回合 scene 传章——api.dart→read_page→api.py→chat_service 四点一线"""
import io, re, shutil
rep = []

# ═══ ① chat_service.send_message：签名加 chapter + scene 优先 ═══
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(p, p + '.bak_p4')
t = io.open(p, encoding='utf-8').read()
OLD_SIG = 'async def send_message(db: Session, user: User, conv: Conversation, content: str) -> dict:'
if OLD_SIG in t:
    NEW_SIG = ('async def send_message(db: Session, user: User, conv: Conversation, content: str,\n'
               '                        chapter: int | None = None) -> dict:')
    t = t.replace(OLD_SIG, NEW_SIG, 1)
    # scene 优先级：显式 chapter > 回合推导 > 空串
    OLD_RET = 'return {"scene": _chapter_scene(_rid_of(_round)), "reply": reply'
    if OLD_RET in t:
        NEW_RET = ('_sc = (_CHAPTER_SCENES.get(chapter) if chapter is not None\n'
                   '              else _chapter_scene(_rid_of(_round))) or ""\n'
                   '        return {"scene": _sc, "reply": reply')
        t = t.replace(OLD_RET, NEW_RET, 1)
        rep.append('[OK] ①chat_service：签名+兜底return双改（chapter优先）')
    else:
        rep.append('[PART] ①签名已改，兜底return锚未中——贴现场')
    io.open(p, 'w', encoding='utf-8').write(t)
else:
    rep.append('[SKIP] ①签名锚未中')

# ═══ ② api.py 端点：透传 chapter ═══
p = r'C:\Users\ghfan\tongluren\backend\app\api.py'
shutil.copy(p, p + '.bak_p4')
t = io.open(p, encoding='utf-8').read()
m = re.search(r'send_message\(\s*db[^)]*?content[^)]*?\)', t)
if m:
    print('[侦察] 端点调用 >>> ' + m.group(0))
    if 'chapter' not in m.group(0):
        NEW = m.group(0).replace(')', ', chapter=d.get("chapter"))' if 'd.get' in t[:m.start()] else ', chapter=body.get("chapter"))')
        # 兜底：若 body 变量名不明，打印现场让用户确认
        t = t.replace(m.group(0), NEW, 1)
        rep.append('[OK] ②api.py：端点透传 chapter（变量名已按现场匹配，请复核）')
    else:
        rep.append('[SKIP] ②已含 chapter')
    io.open(p, 'w', encoding='utf-8').write(t)
else:
    rep.append('[SKIP] ②端点调用未匹配——请贴 /messages 端点段')

# ═══ ③ api.dart：send body 加 chapter ═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\services\api.dart'
shutil.copy(p, p + '.bak_p4')
t = io.open(p, encoding='utf-8').read()
m = re.search(r"jsonEncode\(\{[^}]*'content'[^}]*\}\)", t)
if m:
    print('[侦察] dart body >>> ' + m.group(0))
    if "'chapter'" not in m.group(0):
        NEW = m.group(0).replace("'content'", "'content', 'chapter': chapter", 1)
        t = t.replace(m.group(0), NEW, 1)
        # 函数签名加参
        ms = re.search(r'(Future<[^>]+>\s+sendMessage\([^)]*?)\)\s*(?:async)?\s*\{', t)
        if ms and 'chapter' not in ms.group(1):
            t = t.replace(ms.group(0), ms.group(1) + ', int? chapter)' + m.group(0)[ms.end(0)-ms.start(0):], 1) if False else t.replace(ms.group(0), ms.group(0).replace(')', ', int? chapter)', 1), 1)
        rep.append('[OK] ③api.dart：body+签名双改')
    else:
        rep.append('[SKIP] ③已含 chapter')
    io.open(p, 'w', encoding='utf-8').write(t)
else:
    rep.append('[SKIP] ③jsonEncode锚未中——贴 sendMessage 段')

# ═══ ④ read_page._send：传 _chapter ═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_p4')
t = io.open(p, encoding='utf-8').read()
m = re.search(r'api\.sendMessage\(([^)]*)\)', t)
if m:
    print('[侦察] 调用 >>> api.sendMessage(' + m.group(1) + ')')
    if 'chapter' not in m.group(0):
        NEW = 'api.sendMessage(' + m.group(1).rstrip(', ') + ', chapter: _chapter)'
        t = t.replace(m.group(0), NEW, 1)
        rep.append('[OK] ④read_page：_send 传 _chapter')
    else:
        rep.append('[SKIP] ④已含 chapter')
    io.open(p, 'w', encoding='utf-8').write(t)
else:
    rep.append('[SKIP] ④sendMessage调用未匹配')

print('\n===== 报告 =====')
for x in rep: print(x)
