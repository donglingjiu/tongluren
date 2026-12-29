# -*- coding: utf-8 -*-
"""p4_fix6：终焊——①json.encode 加 chapter ②scene 空串过滤"""
import io, shutil
rep = []
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_p4f')
t = io.open(p, encoding='utf-8').read()

OLD1 = "body: json.encode({'content': text.trim()})"
NEW1 = "body: json.encode({'content': text.trim(), 'chapter': _chapter})"
if OLD1 in t:
    t = t.replace(OLD1, NEW1, 1)
    rep.append('[OK] ①请求体焊 chapter: _chapter——四点一线最后断点闭合')
else:
    rep.append('[SKIP] ①——贴现状')

OLD2 = "if (d['scene'] != null) _bgScene = d['scene'].toString();"
NEW2 = "final _s = d['scene']; if (_s != null && _s.toString().isNotEmpty) _bgScene = _s.toString();"
if OLD2 in t:
    t = t.replace(OLD2, NEW2, 1)
    rep.append('[OK] ②scene 空串过滤——safe 返回不再清空背景')
else:
    rep.append('[SKIP] ②——贴现状')

io.open(p, 'w', encoding='utf-8').write(t)
print('\n===== 报告 =====')
for x in rep: print(x)
