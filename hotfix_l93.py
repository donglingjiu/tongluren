# -*- coding: utf-8 -*-
"""hotfix_l93：正则删除越界 _pick(d,...)——build 报错直指（非盲猜），容错空格/换行"""
import io, re, shutil
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(p, p + '.bak_hot')
t = io.open(p, encoding='utf-8').read()
pat = re.compile(r"final _epScene = _pick\(d,\s*\['scene'\],\s*''\);\s*")
m = pat.search(t)
if m:
    i = m.start()
    print('[HIT] 现场 >>> ' + t[max(0,i-100):i+220].replace('\n',' | ')[:340])
    t = pat.sub('', t, count=1)
    io.open(p, 'w', encoding='utf-8').write(t)
    print('[OK] 越界引用已删 —— 现在重 build')
else:
    print('[SKIP] 未匹配 —— 等 dump3 按行号删')
