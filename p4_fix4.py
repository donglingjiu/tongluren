# -*- coding: utf-8 -*-
"""p4_fix4：①删 SCENE_DEBUG 调试残留（_sc炸弹）②api.py L86 真端点加 chapter ③api.dart send真身加chapter ④read_page调用处侦察+精修"""
import io, re, shutil
rep = []

# ═══ ① chat_service：删 SCENE_DEBUG 残留 ═══
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(p, p + '.bak_p4d')
t = io.open(p, encoding='utf-8').read()
n = len(re.findall(r'print\("SCENE_DEBUG:"[^\n]*\n?', t))
t2 = re.sub(r'[ \t]*print\("SCENE_DEBUG:"[^\n]*\n?', '', t)
if n:
    io.open(p, 'w', encoding='utf-8').write(t2)
    rep.append(f'[OK] ①删除 {n} 行 SCENE_DEBUG 残留——_sc 炸弹拆除，回合 500 终结')

# ═══ ② api.py L86 真端点加 chapter ═══
p = r'C:\Users\ghfan\tongluren\backend\app\api.py'
shutil.copy(p, p + '.bak_p4d')
t = io.open(p, encoding='utf-8').read()
OLD = 'chat_service.send_message(db, user, conv, body.content)'
if OLD in t:
    t = t.replace(OLD, OLD[:-1] + ', chapter=body.chapter)', 1)
    rep.append('[OK] ②L86 真端点透传 body.chapter')
else:
    rep.append('[SKIP] ②锚未中——贴 L86 上下文')
io.open(p, 'w', encoding='utf-8').write(t)

# ═══ ③ api.dart send 真身 ═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\api.dart'
shutil.copy(p, p + '.bak_p4d')
t = io.open(p, encoding='utf-8').read()
OLD_SIG = 'static Future<Map<String, dynamic>> send(String text) async {'
NEW_SIG = 'static Future<Map<String, dynamic>> send(String text, {int? chapter}) async {'
if OLD_SIG in t:
    t = t.replace(OLD_SIG, NEW_SIG, 1)
    rep.append('[OK] ③a send 签名加 {int? chapter}')
OLD_BODY = "{'content': text}"
if OLD_BODY in t:
    t = t.replace(OLD_BODY, "{'content': text, if (chapter != null) 'chapter': chapter}", 1)
    rep.append('[OK] ③b body 加 chapter（null 不发键）')
io.open(p, 'w', encoding='utf-8').write(t)

# ═══ ④ read_page 调用处（宽侦察+精修）═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_p4d')
t = io.open(p, encoding='utf-8').read()
hits = re.findall(r'[^\n]*send\([^\n]*', t)
print('[侦察] read_page 含 send( 的行：')
for h in hits: print('   ', h.strip())
m = re.search(r'(\w+(?:\.\w+)*)\.send\(([^)]*)\)', t)
if m and 'chapter' not in m.group(0):
    args = m.group(2).rstrip().rstrip(',')
    t = t.replace(m.group(0), m.group(1) + '.send(' + args + ', chapter: _chapter)', 1)
    rep.append(f'[OK] ④调用处 {m.group(1)}.send 加 chapter: _chapter')
    io.open(p, 'w', encoding='utf-8').write(t)
else:
    rep.append('[SKIP] ④按侦察行手工定位')

print('\n===== 报告 =====')
for x in rep: print(x)
