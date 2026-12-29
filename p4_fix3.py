# -*- coding: utf-8 -*-
"""p4_fix3：dart 侧收尾——lib/api.dart 签名+body 加 chapter；read_page 调用处传 _chapter"""
import io, re, shutil
rep = []

# ═══ ① lib/api.dart ═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\api.dart'
shutil.copy(p, p + '.bak_p4c')
t = io.open(p, encoding='utf-8').read()
m = re.search(r'(Future[\s\S]{0,80}?\s+sendMessage\s*\()([^)]*)(\)\s*(?:async\s*)?\{)', t)
if m:
    print('[侦察] sendMessage 签名 >>> ' + m.group(1) + m.group(2) + m.group(3))
    if 'chapter' not in m.group(2):
        params = m.group(2).rstrip()
        add = ', {int? chapter}' if params and not params.endswith(',') else ' {int? chapter}'
        t = t.replace(m.group(0), m.group(1) + params + add + m.group(3), 1)
        rep.append('[OK] ①a 签名加 {int? chapter}')
    else:
        rep.append('[SKIP] ①a 签名已含 chapter')
    # body：找 sendMessage 函数体内的 jsonEncode（'content' 特征限定）
    mb = re.search(r"jsonEncode\(\{[^}]*'content'[^}]*\}\)", t)
    if mb:
        print('[侦察] body >>> ' + mb.group(0))
        if "'chapter'" not in mb.group(0):
            nb = mb.group(0).replace("'content'", "'content', if (chapter != null) 'chapter': chapter", 1)
            t = t.replace(mb.group(0), nb, 1)
            rep.append('[OK] ①b body 加 chapter（null 时不发键）')
    else:
        rep.append('[SKIP] ①b jsonEncode 未匹配——贴 sendMessage 函数体')
    io.open(p, 'w', encoding='utf-8').write(t)
else:
    rep.append('[SKIP] ①签名未匹配——贴 lib/api.dart 的 sendMessage 段')

# ═══ ② read_page.dart 调用处 ═══
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_p4c')
t = io.open(p, encoding='utf-8').read()
m = re.search(r'(\w+)\.sendMessage\(([^)]*)\)', t)
if m:
    print('[侦察] 调用 >>> ' + m.group(0))
    if 'chapter' not in m.group(0):
        args = m.group(2).rstrip().rstrip(',')
        t = t.replace(m.group(0), m.group(1) + '.sendMessage(' + args + ', chapter: _chapter)', 1)
        rep.append('[OK] ②调用处加 chapter: _chapter')
    else:
        rep.append('[SKIP] ②已含 chapter')
    io.open(p, 'w', encoding='utf-8').write(t)
else:
    rep.append('[SKIP] ②调用未匹配——可能是裸函数调用，贴 _send 段')

print('\n===== 报告 =====')
for x in rep: print(x)
