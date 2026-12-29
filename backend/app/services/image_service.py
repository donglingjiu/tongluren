"""剧情配图：CogView文生图 → 本地转存 → 缓存复用 → 失败降级
URL走 /api/scene-file 显式路由（绕开Flutter根接管，不依赖静态挂载）"""
import hashlib, json
from pathlib import Path
import httpx
from ..config import settings

SCENE_DIR = Path(__file__).resolve().parents[1] / "web" / "scenes"
APPEARANCE_FILE = SCENE_DIR / "appearance.json"
STYLE_SUFFIX = "，统一国创动画电影质感插画风格，柔和电影光影，高细节，横版构图"

def _appearance_of(character_name: str) -> str:
    if not character_name or not APPEARANCE_FILE.exists():
        return ""
    try:
        data = json.loads(APPEARANCE_FILE.read_text(encoding="utf-8-sig"))
        return data.get(character_name, "")
    except Exception as e:
        print(f"[image] 外观卡读取失败({e})，本次忽略外观一致性")
        return ""

def _scene_dir(line_key: str) -> Path:
    d = SCENE_DIR / line_key
    d.mkdir(parents=True, exist_ok=True)
    return d

def cached_url(line_key: str, node_key: str, scene_tag: str) -> str | None:
    ck = hashlib.md5(f"{node_key}|{scene_tag}".encode()).hexdigest()[:10]
    f = _scene_dir(line_key) / f"{node_key}_{ck}.png"
    return f"/api/scene-file/{line_key}/{f.name}" if f.exists() else None

async def generate_scene_image(line_key: str, node_key: str, scene_desc: str,
                               scene_tag: str = "default",
                               character_name: str = "") -> str | None:
    hit = cached_url(line_key, node_key, scene_tag)
    if hit:
        return hit
    look = _appearance_of(character_name)
    prompt = (look + "，" if look else "") + scene_desc + STYLE_SUFFIX
    ck = hashlib.md5(f"{node_key}|{scene_tag}".encode()).hexdigest()[:10]
    out = _scene_dir(line_key) / f"{node_key}_{ck}.png"
    try:
        async with httpx.AsyncClient(timeout=60) as cli:
            r = await cli.post(
                f"{settings.llm_base_url}/images/generations",
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={"model": settings.image_model,
                      "prompt": prompt, "size": settings.image_size})
            if r.status_code != 200:
                print(f"[image] HTTP {r.status_code}: {r.text[:200]}")
                return None
            url = r.json()["data"][0]["url"]
        async with httpx.AsyncClient(timeout=60, follow_redirects=True) as cli:
            img = await cli.get(url)  # 官方临时URL仅30天，必须转存
            img.raise_for_status()
        out.write_bytes(img.content)
        return f"/api/scene-file/{line_key}/{out.name}"
    except Exception as e:
        print(f"[image] generate failed: {type(e).__name__}: {e}")
        return None