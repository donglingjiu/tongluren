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
