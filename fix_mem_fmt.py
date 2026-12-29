# -*- coding: utf-8 -*-
import io
p = r'C:\Users\ghfan\tongluren\backend\app\services\memory_service.py'
tc = io.open(p, encoding='utf-8').read()
old = '- 只输出 JSON: {"memories": ["...", "..."]}'
new = '- 只输出 JSON: {{"memories": ["...", "..."]}}'
n = tc.count(old)
print('HITS=', n)
if n == 1:
    tc = tc.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='').write(tc)
    print('PATCHED OK')
else:
    print('ABORT')
