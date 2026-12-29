# -*- coding: utf-8 -*-
import io
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
tc = io.open(p, encoding='utf-8').read()
old = (
    "        _sc = SCENE_ANCHOR.get(_round.get('scene', ''), '')\n"
    "    print(\"SCENE_DEBUG:\", _round.get(\"scene\", \"NOSCENE\"), \"|\", (_sc[:40] if _sc else \"EMPTY_SC\"))\n"
    "    if _sc:"
)
new = (
    "    _sc = SCENE_ANCHOR.get(_round.get('scene', ''), '')\n"
    "    if _sc:"
)
n = tc.count(old)
print('HITS=', n)
if n == 1:
    tc = tc.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='').write(tc)
    print('PATCHED OK')
else:
    print('ABORT - structure mismatch')
