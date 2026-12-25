# -*- coding: utf-8 -*-
"""p3_rescue：①heroes 目录急救 ②main.py mount 加固（is_dir 防炸） ③no-cache 宽松定位插入"""
import io, os, re, shutil
ROOT = r'C:\Users\ghfan\tongluren'
rep = []

# ① heroes 空目录急救（StaticFiles 对空目录合法——服务先起来）
hd = os.path.join(ROOT, 'backend', 'app', 'web', 'heroes')
os.makedirs(hd, exist_ok=True)
rep.append(f'[OK] heroes 目录确保存在（暂空）: {hd}')

# ② main.py：mount 前判存在 + no-cache 宽松插入
p = os.path.join(ROOT, 'backend', 'app', 'main.py')
shutil.copy(p, p + '.bak_rc')
t = io.open(p, encoding='utf-8').read()

OLD_MOUNT = 'app.mount("/heroes", StaticFiles(directory=WEB_DIR / "heroes"), name="heroes")'
if OLD_MOUNT in t:
    NEW_MOUNT = ('if (WEB_DIR / "heroes").is_dir():\n'
                 '    app.mount("/heroes", StaticFiles(directory=WEB_DIR / "heroes"), name="heroes")\n'
                 'else:\n'
                 '    print("[warn] web/heroes 缺失——立绘通道暂关（服务照常启动）")')
    t = t.replace(OLD_MOUNT, NEW_MOUNT, 1)
    rep.append('[OK] /heroes mount 已加 is_dir 防炸（锚来自报错栈原文）')
else:
    rep.append('[SKIP] mount 锚未命中')

if '_p3_nocache' in t:
    rep.append('[SKIP] no-cache：已存在')
else:
    m = re.search(r'app\.add_middleware\([\s\S]*?\)\s*\n', t)   # 非贪婪匹配整个 add_middleware 块（容错任意换行/缩进）
    if m:
        print('[HIT] add_middleware 原文 >>> ' + m.group(0)[:200])
        BLOCK = ('\n# P3-3: web 产物一律 no-cache（304 绝后患——FastAPI 版）\n'
                 '@app.middleware("http")\n'
                 'async def _p3_nocache(request, call_next):\n'
                 '    resp = await call_next(request)\n'
                 '    p = request.url.path\n'
                 '    if p == "/" or p.endswith(".js") or p.endswith(".json") or p.startswith("/assets/"):\n'
                 '        resp.headers["Cache-Control"] = "no-cache, must-revalidate"\n'
                 '    return resp\n')
        t = t[:m.end()] + BLOCK + t[m.end():]
        rep.append('[OK] no-cache 中间件插入 add_middleware 块之后')
    else:
        rep.append('[SKIP] no-cache：请贴 main.py L14-22 原文')

io.open(p, 'w', encoding='utf-8').write(t)
print('\n'.join(rep))
