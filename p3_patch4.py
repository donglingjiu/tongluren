# -*- coding: utf-8 -*-
"""p3_patch4：safe 分支 scene 改空串（背景保持现状，不依赖 _round）"""
import io, shutil
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(p, p + '.bak_safe2')
t = io.open(p, encoding='utf-8').read()
OLD = 'return {"scene": _chapter_scene(_rid_of(_round)), "reply": _safe'
if OLD in t:
    t = t.replace(OLD, 'return {"scene": "", "reply": _safe', 1)
    io.open(p, 'w', encoding='utf-8').write(t)
    print('[OK] safe 分支 scene 改空串——前端空值不更新背景，安全拦截时背景保持')
else:
    print('[SKIP] 未找到——贴现状')
