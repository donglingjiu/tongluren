# -*- coding: utf-8 -*-
import io
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
tc = io.open(p, encoding='utf-8').read()
old = '"choices": _round_choices, "mode": "narration",'
new = ('"choices": _round_choices, "chapter_title": _round.get("chapter_title", ""), '
       '"chapter_idx": _round.get("chapter_idx", 1), "mode": "narration",')
n = tc.count(old)
print('HITS=', n)
if n == 1:
    tc = tc.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='').write(tc)
    print('PATCHED OK')
else:
    print('ABORT')
