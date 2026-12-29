# -*- coding: utf-8 -*-
"""p4_fix5：①api.py 裸调用形态加 chapter ②read_page _send 内部侦察+精修"""
import io, re, shutil
rep = []

# ═══ ① api.py 裸形态（要求 content 后紧跟 ) ——只命中第二处，不碰已修的第一处）═══
p = r'C:\Users\ghfan\tongluren\backend\app\api.py'
shutil.copy(p, p + '.bak_p4e')
t = io.open(p, encoding='utf-8').read()
if 'send_message(db, user, conv, body.content)' in t:
    t = t.replace('send_message(db, user, conv, body.content)',
                  'send_message(db, user, conv, body.content, chapter=body.chapter)', 1)
    rep.append('[OK] ①真端点透传 body.chapter')
else:
    rep.append('[SKIP] ①裸锚未中——贴 /messages 端点段')
io.open(p, 'w', encoding='utf-8').write(t)

# ═══ ② read_page：侦察 Api.send 调用形态 ═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_p4e')
t = io.open(p, encoding='utf-8').read()
hits = re.findall(r'[^\n]*Api\.[^\n]*', t)
print('[侦察] read_page 含 Api. 的行：')
for h in hits: print('   ', h.strip())
m = re.search(r'(Api\.send\()([^)]*)\)', t)
if m and 'chapter' not in m.group(0):
    args = m.group(2).rstrip().rstrip(',')
    t = t.replace(m.group(0), m.group(1) + args + ', chapter: _chapter)', 1)
    rep.append('[OK] ②_send 内 Api.send 加 chapter: _chapter')
elif m:
    rep.append('[SKIP] ②已含 chapter')
else:
    rep.append('[SKIP] ②Api.send 未中——按侦察行手工定位')
io.open(p, 'w', encoding='utf-8').write(t)

print('\n===== 报告 =====')
for x in rep: print(x)
