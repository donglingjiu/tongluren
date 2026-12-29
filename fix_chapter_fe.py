# -*- coding: utf-8 -*-
import io
p = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
tc = io.open(p, encoding='utf-8').read()
old = "final aff = d['affinity'];"
new = ("final aff = d['affinity']; final ct = d['chapter_title']; "
       "if (ct is String && ct.isNotEmpty) _chapterTitle = ct; "
       "final ci = d['chapter_idx']; if (ci is num) _chapter = ci.toInt();")
n = tc.count(old)
print('HITS=', n)
if n == 1:
    tc = tc.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='').write(tc)
    print('PATCHED OK')
else:
    print('ABORT')
