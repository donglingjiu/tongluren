# -*- coding: utf-8 -*-
import io
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
tc = io.open(p, encoding='utf-8').read()

# 2a: _director L49 —— 预写回合带章号
old_a = '"direction": r.get("direction", ""), "choices": r.get("choices") or []}'
new_a = '"direction": r.get("direction", ""), "choices": r.get("choices") or [], "chapter_title": ep.get("title", ""), "chapter_idx": t // rpe + 1}'

# 2b: _director L51 —— roam 回退带最后一章
old_b = '"hook": roam.get("hook", ""), "mood": roam.get("mood", ""), "choices": roam.get("choices") or []}'
new_b = '"hook": roam.get("hook", ""), "mood": roam.get("mood", ""), "choices": roam.get("choices") or [], "chapter_title": (eps[-1].get("title", "") if eps else ""), "chapter_idx": len(eps)}'

# 2c: API return —— 带出给前端
old_c = 'return {"scene": scene, "reply": reply, "choices": _round_choices,'
new_c = 'return {"scene": scene, "reply": reply, "choices": _round_choices, "chapter_title": _round.get("chapter_title", ""), "chapter_idx": _round.get("chapter_idx", 1),'

for tag, o, n in [("2a", old_a, new_a), ("2b", old_b, new_b), ("2c", old_c, new_c)]:
    k = tc.count(o)
    print(tag, 'HITS=', k)
    if k == 1:
        tc = tc.replace(o, n)
    else:
        print('ABORT', tag)
        raise SystemExit(1)
io.open(p, 'w', encoding='utf-8', newline='').write(tc)
print('PATCHED OK x3')
