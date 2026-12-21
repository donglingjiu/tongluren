# CogVideoX 预生成流水线：立绘首帧 + 影视提示词 -> 每集开场视频落盘
import base64, time, requests
from pathlib import Path
from ..config import settings

API = settings.llm_base_url.rstrip("/")
KEY = settings.llm_api_key
BASE = Path(__file__).resolve().parent / "web"
VID_DIR = BASE / "videos"
HERO_DIR = BASE / "heroes"
VID_DIR.mkdir(parents=True, exist_ok=True)
MODEL = "cogvideox-2"
CHARACTER_DESC = "一位25岁的中国女性，齐肩黑色短发，轮廓利落，穿黑色轻量冲锋衣，写实电影质感，浅景深"


def _first_frame(scene):
    hits = list(HERO_DIR.glob(scene + ".*"))
    if not hits:
        return None
    data = base64.b64encode(hits[0].read_bytes()).decode()
    return "data:image/jpeg;base64," + data

def submit_video(prompt, scene):
    body = {"model": MODEL, "prompt": (CHARACTER_DESC + "，" + prompt)[:512], "quality": "speed"}
    img = _first_frame(scene)
    if img:
        body["first_frame_image_url"] = img
    r = requests.post(API + "/videos/generations", headers={"Authorization": "Bearer " + KEY}, json=body, timeout=30)
    r.raise_for_status()
    return r.json()["id"]

def poll_video(task_id):
    r = requests.get(API + "/videos/generations/" + task_id, headers={"Authorization": "Bearer " + KEY}, timeout=30)
    r.raise_for_status()
    return r.json()

def fetch_video(task_id, out, max_wait=600):
    deadline = time.time() + max_wait
    while time.time() < deadline:
        j = poll_video(task_id)
        st = j.get("task_status")
        if st == "SUCCESS":
            url = j["video_result"][0]["url"]
            out.write_bytes(requests.get(url, timeout=120).content)
            return out
        if st == "FAIL":
            raise RuntimeError("video task failed: " + str(j))
        time.sleep(20)
    raise TimeoutError("video polling timeout")

def ensure_video(ep_id, scene, prompt):
    out = VID_DIR / ("ep" + str(ep_id) + ".mp4")
    if out.exists() and out.stat().st_size > 10000:
        return "/videos/ep" + str(ep_id) + ".mp4"
    tid = submit_video(prompt, scene)
    fetch_video(tid, out)
    return "/videos/ep" + str(ep_id) + ".mp4"
