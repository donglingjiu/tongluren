from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from .database import Base, engine
from .api import router
from .config import settings

@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    yield

app = FastAPI(title="TongLuRen", version="0.1.1", lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

# P3-3: web 产物一律 no-cache（304 绝后患——FastAPI 版）
@app.middleware("http")
async def _p3_nocache(request, call_next):
    resp = await call_next(request)
    p = request.url.path
    if p == "/" or p.endswith(".js") or p.endswith(".json") or p.startswith("/assets/"):
        resp.headers["Cache-Control"] = "no-cache, must-revalidate"
    return resp
app.include_router(router, prefix="/api"); from .routers.script_router import router as script_router; app.include_router(script_router)

WEB_DIR = Path(__file__).resolve().parent / "web"

if (WEB_DIR / "heroes").is_dir():
    app.mount("/heroes", StaticFiles(directory=WEB_DIR / "heroes"), name="heroes")
else:
    print("[warn] web/heroes 缺失——立绘通道暂关（服务照常启动）")

@app.get("/healthz")
def healthz():
    return {"ok": True, "model": settings.llm_model,
            "key_loaded": bool(settings.llm_api_key),
            "embedding_ready": bool(settings.emb_key)}

@app.get("/", response_class=HTMLResponse)
def index():
    return FileResponse(WEB_DIR / "index.html", media_type="text/html")

PRIVACY = """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<title>隐私政策 · 同路人</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{font-family:system-ui;max-width:720px;margin:40px auto;padding:0 16px;line-height:1.8}
h2{border-bottom:1px solid #ddd;padding-bottom:6px}</style></head><body>
<h1>隐私政策（简版）</h1>
<h2>1. 我们收集什么</h2>
<p>设备标识（免注册登录用）、你与AI角色的对话内容、由此生成的记忆摘要与语言风格特征。</p>
<h2>2. 语言风格学习（重点条款）</h2>
<p>为提供"角色逐渐学会你说话方式"的功能，系统会分析你的对话文本，提取口头禅、语气、句式等
语言特征并存储。<b>此功能默认开启，可随时关闭</b>；关闭后停止风格分析。</p>
<h2>3. 存储与安全</h2>
<p>数据存储于中华人民共和国境内服务器；全站 HTTPS 传输；仅用于产品功能，不对外出售。</p>
<h2>4. 删除权</h2>
<p>发送邮件至 support@donglingjiu.top 可申请删除账号及全部数据，7个工作日内处理。</p>
<h2>5. 未成年人</h2>
<p>本产品不面向未满14周岁儿童；未成年人使用需监护人同意。</p>
</body></html>"""

@app.get("/privacy", response_class=HTMLResponse)
def privacy():
    return PRIVACY

# ═══ 组P2 v0.8：Flutter 构建产物接管根路径（原版 index.html 退役 .v1.bak）═══
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_ROOT = _os.path.dirname(_os.path.dirname(_HERE))
_FRONT_BUILD = _os.path.join(_ROOT, "frontend", "build", "web")
if _os.path.isdir(_FRONT_BUILD) and not any(getattr(_r, "name", "") == "web" for _r in app.router.routes):
    from fastapi.staticfiles import StaticFiles as _SF
    # 移除既有 "/" 显式路由（原版 FileResponse）
    app.router.routes = [_r for _r in app.router.routes
                         if not (getattr(_r, "path", None) == "/" and getattr(_r, "methods", None) == {"GET"})]
    # html=True：目录服务 + 自动 index.html；/api 与 /heroes 先注册，优先匹配不受影响
    app.mount("/", _SF(directory=_FRONT_BUILD, html=True), name="web")
    print("[P2] Flutter 构建产物已接管 / ——单服务单端口")


# ====== 剧情配图静态目录 ======
_scenes_dir = Path(__file__).resolve().parent / "web" / "scenes"
_scenes_dir.mkdir(exist_ok=True)
app.mount("/scenes", StaticFiles(directory=str(_scenes_dir)), name="scenes")

# ====== P2fix：/scenes 静态挂载提权到路由首位（幂等，优先于Flutter根接管） ======
from starlette.routing import Mount as _StMount
from pathlib import Path as _PfxPath
from fastapi.staticfiles import StaticFiles as _StFiles

_sc = [r for r in app.routes if isinstance(r, _StMount) and getattr(r, "path", "") == "/scenes"]
if not _sc:
    _d = _PfxPath(__file__).resolve().parent / "web" / "scenes"
    _d.mkdir(exist_ok=True)
    _sc = [_StMount("/scenes", _StFiles(directory=str(_d)), name="scenes")]
    app.routes.append(_sc[0])
for _m in _sc:
    if _m in app.routes:
        app.routes.remove(_m)
app.routes.insert(0, _sc[0])
print("[P2fix] /scenes mount 提权至路由首位")

# ====== P2fix-v2：/scenes 静态挂载提权（可选增强；图片主链路已走/api/scene-file，不依赖此处） ======
print("[P2fix-v2] main.py 追加代码已加载")
from starlette.routing import Mount as _StMount
from pathlib import Path as _PfxPath
from fastapi.staticfiles import StaticFiles as _StFiles

_sc = [r for r in app.routes if isinstance(r, _StMount) and getattr(r, "path", "") == "/scenes"]
if not _sc:
    _d = _PfxPath(__file__).resolve().parent / "web" / "scenes"
    _d.mkdir(exist_ok=True)
    _sc = [_StMount("/scenes", _StFiles(directory=str(_d)), name="scenes")]
    app.routes.append(_sc[0])
for _m in _sc:
    if _m in app.routes:
        app.routes.remove(_m)
app.routes.insert(0, _sc[0])
print("[P2fix-v2] /scenes mount 提权至路由首位")

# ====== P2fix-v3：启动预探测免费模型（导入app时执行一次；已有循环环境自动跳过） ======
import asyncio as _aio3
try:
    from app.services import llm_client as _lc3
    _aio3.run(_lc3.resolve_model())
    print(f"[P2fix-v3] 启动预探测锁定模型: {_lc3._resolved_model}")
except Exception as _e3:
    print(f"[P2fix-v3] 预探测跳过({_e3.__class__.__name__})——首次对话时将自动探测")

# ═══ P5：Vue dist 接管根路径（Flutter SPA 退役；回滚：删除本块即恢复） ═══
import os as _os5
from starlette.routing import Mount as _StMount5
from fastapi.staticfiles import StaticFiles as _SF5
_VUE_DIST = _os5.path.join(_os5.path.dirname(_os5.path.dirname(_os5.path.dirname(_os5.path.abspath(__file__)))), "dist")
if _os5.path.isdir(_VUE_DIST):
    app.router.routes = [_r for _r in app.router.routes
                         if not ((getattr(_r, "path", None) == "/" and getattr(_r, "methods", None) == {"GET"})
                                 or (isinstance(_r, _StMount5) and getattr(_r, "path", "") == "/"))]
    app.mount("/", _SF5(directory=_VUE_DIST, html=True), name="vue")
    print("[P5] Vue dist 已接管 / ——Flutter SPA 退役")
else:
    print("[P5] dist 缺失——维持现状")

# ═══ P5B：按 name 清除根挂载（Mount.path 被 rstrip 为空串，path=="/" 永假——改用 name 定位） ═══
import os as _os5b
from starlette.routing import Mount as _StMount5b
from fastapi.staticfiles import StaticFiles as _SF5b
_VUE_DIST5b = _os5b.path.join(_os5b.path.dirname(_os5b.path.dirname(_os5b.path.dirname(_os5b.path.abspath(__file__)))), "dist")
if _os5b.path.isdir(_VUE_DIST5b):
    _n0 = len(app.router.routes)
    app.router.routes = [_r for _r in app.router.routes
                         if not (isinstance(_r, _StMount5b) and getattr(_r, "name", "") in ("web", "vue"))]
    _n1 = len(app.router.routes)
    app.mount("/", _SF5b(directory=_VUE_DIST5b, html=True), name="vue")
    print("[P5B] 移除旧根挂载", _n0 - _n1, "个；Vue dist 接管 /")
else:
    print("[P5B] dist 缺失——维持现状")

# ═══ P6: favicon.ico fallback (explicit route promoted to top - root mount would swallow it) ═══
import os as _os6
from fastapi.responses import FileResponse as _FR6
_FAV6 = _os6.path.join(_os6.path.dirname(_os6.path.dirname(_os6.path.dirname(_os6.path.abspath(__file__)))), "dist", "favicon.svg")
@app.get("/favicon.ico", include_in_schema=False)
def _favicon6():
    return _FR6(_FAV6, media_type="image/svg+xml")
for _r in [_r for _r in app.routes if getattr(_r, "path", "") == "/favicon.ico"]:
    app.routes.remove(_r)
    app.routes.insert(0, _r)
print("[P6] favicon.ico -> svg fallback route promoted")