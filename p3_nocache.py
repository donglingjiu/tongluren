# -*- coding: utf-8 -*-
"""p3_nocache：FastAPI 版 no-cache 中间件——锚自 dump3 原文逐字符复制"""
import io, shutil
p = r'C:\Users\ghfan\tongluren\backend\app\main.py'
shutil.copy(p, p + '.bak_nc')
t = io.open(p, encoding='utf-8').read()
if '_p3_nocache' in t:
    print('[SKIP] 已存在')
else:
    OLD = 'app.add_middleware(CORSMiddleware, allow_origins=["*"],\n    allow_methods=["*"], allow_headers=["*"])'
    NEW = (OLD + '\n\n# P3-3: web 产物一律 no-cache（304 陈旧绝后患——FastAPI 版）\n'
           '@app.middleware("http")\n'
           'async def _p3_nocache(request, call_next):\n'
           '    resp = await call_next(request)\n'
           '    p = request.url.path\n'
           '    if p == "/" or p.endswith(".js") or p.endswith(".json") or p.startswith("/assets/"):\n'
           '        resp.headers["Cache-Control"] = "no-cache, must-revalidate"\n'
           '    return resp')
    if OLD in t:
        io.open(p, 'w', encoding='utf-8').write(t.replace(OLD, NEW, 1))
        print('[OK] no-cache 中间件已挂（CORS 之后）——重启后端生效')
    else:
        print('[SKIP] 锚未命中——贴 main.py L16-22 原文')
