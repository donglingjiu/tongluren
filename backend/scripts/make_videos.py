# 批量预生成开场视频：python scripts/make_videos.py 1 或 all
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.video_service import ensure_video

SCRIPT = Path(__file__).resolve().parents[1] / "app" / "data" / "script.json"

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "1"
    data = json.loads(SCRIPT.read_text(encoding="utf-8"))
    eps = [(e, ch["scene"]) for ch in data["chapters"] for e in ch["eps"]]
    todo = eps if arg == "all" else [eps[int(arg) - 1]]
    for e, scene in todo:
        prompt = e.get("video_prompt") or (e["hook"] + " " + e["mood"])
        print("== ep" + str(e["id"]) + " 《" + e["title"] + "》 scene=" + scene)
        try:
            url = ensure_video(e["id"], scene, prompt)
            print("  OK -> " + url)
        except Exception as ex:
            print("  FAIL:", ex)

main()
