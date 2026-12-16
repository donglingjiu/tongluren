"""资产自动索引器 v2: hero_in/*.png -> 压缩 -> GLM-4V分析 -> 白名单归一 -> manifest.json
v2修复: 1)跳过preview并压缩到768px 2)scene强制归一白名单(修复中文/斜杠炸路径) 3)稳健解析名称与置信度"""
import base64, io, json, re, shutil, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import httpx
from PIL import Image
from app.config import settings

ROOT = Path(__file__).resolve().parents[1]
IN_DIR = ROOT.parent / "hero_in"
OUT_DIR = ROOT / "app" / "web" / "heroes"
MANIFEST = OUT_DIR / "manifest.json"
PINYIN = {"苏晚晴": "su", "老周": "zhou", "林小满": "man"}
SCENES = ("city", "mountain", "campfire", "casual")

SCENE_KW = {
    "city": ("city", "都市", "城市", "通勤", "职场", "办公", "街道", "街景", "天台", "公园", "地铁", "电梯", "书店", "正式"),
    "mountain": ("mountain", "户外", "山", "徒步", "登山", "冲锋衣", "背包", "装备", "雪", "露营", "垭口"),
    "campfire": ("campfire", "篝火", "夜", "星空", "围巾", "烛光", "温暖"),
    "casual": ("casual", "休闲", "日常", "居家", "咖啡", "四季", "生活"),
}

def norm_scene(raw) -> str:
    s = re.sub(r"\s+", "", str(raw or "")).lower()
    if s in SCENES:
        return s
    for key, kws in SCENE_KW.items():
        if any(w in s for w in kws):
            return key
    return "casual"

def norm_name(raw) -> str:
    s = str(raw or "").strip().replace(" ", "")
    for n in PINYIN:
        if n in s:
            return n
    return ""

def to_b64(path: Path, max_side=768, quality=85) -> str:
    img = Image.open(path).convert("RGB")
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality)
    return base64.b64encode(buf.getvalue()).decode()

PROMPT = """你是角色资产分析师。三位预设角色档案：
1. 苏晚晴：28岁女性，棕褐色齐肩短发，气质冷静清冷，都市通勤装或户外冲锋衣
2. 老周：45岁男性，稳重可靠，夹克公文包或户外向导装
3. 林小满：22岁女性，文艺元气，白裙牛仔外套或休闲装
分析图片，只输出严格JSON（禁止任何多余文字）：
{"gender":"女|男","age":"青年|中年|老年","outfit":"服装简述","mood":"表情情绪","scene":"city|mountain|campfire|casual","match":{"name":"苏晚晴|老周|林小满|无","confidence":0.0},"reason":"一句话"}
scene四选一：都市/职场/街道=city；户外/山野/装备=mountain；夜晚/篝火/夜话=campfire；日常休闲=casual"""

def analyze(b64: str) -> dict:
    body = {"model": "glm-4v-flash", "temperature": 0.1,
            "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                {"type": "text", "text": PROMPT}]}]}
    r = httpx.post(f"{settings.llm_base_url}/chat/completions",
                   headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                   json=body, timeout=90)
    r.raise_for_status()
    text = r.json()["choices"][0]["message"]["content"]
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else {}

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = []
    if IN_DIR.exists():
        files = [f for f in sorted(IN_DIR.glob("*.png"))
                 if not f.stem.lower().startswith("preview")]
    if not files:
        print(f"NOT FOUND: {IN_DIR}")
        return
    manifest = {}
    if MANIFEST.exists():
        try:
            manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}
    ok = kept = skip = 0
    for f in files:
        try:
            info = analyze(to_b64(f))
        except httpx.HTTPStatusError as e:
            skip += 1; print(f"[skip] {f.name}: HTTP {e.response.status_code}"); continue
        except Exception as e:
            skip += 1; print(f"[skip] {f.name}: {type(e).__name__}"); continue
        time.sleep(0.4)
        if not info:
            skip += 1; print(f"[skip] {f.name}: 未解析出JSON"); continue
        name = norm_name((info.get("match") or {}).get("name"))
        try:
            conf = float((info.get("match") or {}).get("confidence") or 0)
        except (TypeError, ValueError):
            conf = 0.0
        conf = min(max(conf, 0.0), 1.0)
        scene = norm_scene(info.get("scene"))
        if name and conf >= 0.4:
            old = manifest.get(name, {}).get(scene)
            if old and float(old.get("confidence", 0)) >= conf:
                kept += 1
                print(f"[kept] {f.name} -> {name}/{scene} (已有更优)")
                continue
            dest = OUT_DIR / f"{PINYIN[name]}_{scene}.png"
            shutil.copyfile(f, dest)
            manifest.setdefault(name, {})[scene] = {
                "file": dest.name, "confidence": round(conf, 2),
                "desc": f"{info.get('outfit', '')} {info.get('mood', '')}".strip()}
            ok += 1
            print(f"[ ok ] {f.name} -> {name}/{scene} conf={conf:.2f} {str(info.get('reason', ''))[:30]}")
        else:
            print(f"[none] {f.name} -> 储备池 (match={name or '无'}, conf={conf:.2f})")
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDONE: new={ok} kept={kept} skip={skip}")
    for n, ss in manifest.items():
        print(f"  {n}: {sorted(ss.keys())}")

if __name__ == "__main__":
    main()
