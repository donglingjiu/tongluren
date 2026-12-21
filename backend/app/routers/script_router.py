from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import json, os

router = APIRouter(prefix="/api/script", tags=["script"])

_P = os.path.join(os.path.dirname(__file__), "..", "data", "script.json")


def _load():
    try:
        with open(_P, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        raise HTTPException(500, "script.json missing")


@router.get("/meta")
def script_meta():
    d = _load()
    m = d.get("meta", {})
    eps = d.get("episodes", [])
    ch = m.get("character", {})
    return {
        "title": m.get("title", ""),
        "preface": m.get("preface", "山一直都在。有人为风景去，有人为忘掉什么去。\n苏晚晴只说：到了山顶，风会把答案吹给你。"),
        "character": {"name": ch.get("name", ""), "sprite": ch.get("sprite", ""), "persona": ch.get("persona", "")},
        "chapters": [
            {"id": i + 1, "title": e.get("title", ""), "scene": e.get("scene", "city"),
             "intro": e.get("intro", e.get("hook", "")), "beats": len(e.get("rounds", {}))}
            for i, e in enumerate(eps)
        ],
    }


@router.get("/ep/{ep_id}")
def script_episode(ep_id: int):
    d = _load()
    eps = d.get("episodes", [])
    if ep_id < 1 or ep_id > len(eps):
        raise HTTPException(404, "episode not found")
    e = eps[ep_id - 1]
    rounds = e.get("rounds", {})
    lines = [{"turn": int(k), **v} for k, v in sorted(rounds.items(), key=lambda kv: int(kv[0]))]
    return {"id": ep_id, "title": e.get("title", ""), "scene": e.get("scene", "city"), "lines": lines}


class EditReq(BaseModel):
    text: str
    action: str


@router.post("/edit")
async def script_edit(req: EditReq):
    from ..services import llm
    prompts = {
        "rewrite": "你是小说编辑。在不改变事实与人物关系的前提下，把下面的段落改写得更生动、更有画面感，长度相近，直接输出结果，不要解释：",
        "continue": "你是小说作者。接着下面的段落自然续写两三句，保持文风与视角一致，直接输出续写内容，不要重复原文：",
        "polish": "你是文字编辑。润色下面的文字：修顺句子、纠正错讹，不改变意思，直接输出结果：",
    }
    p = prompts.get(req.action)
    if not p:
        raise HTTPException(400, "unknown action")
    out = await llm.chat([{"role": "user", "content": p + "\n\n" + req.text}])
    return {"text": out}