"""创新点①：共同经历记忆
- 记忆是"一起做过某事"，沉淀文案必须"我们……"句式
- embedding 存 JSON，检索用纯 Python 余弦；无 Embedding 配置自动降级关键词
"""
import re, math
from sqlalchemy.orm import Session
from ..config import settings
from ..models import MemoryEntry
from .llm_client import llm, extract_json

SUMMARY_PROMPT = """你是记忆沉淀器。阅读以下用户与AI角色的户外结伴对话，
提炼1~2条"共同经历"记忆。要求：
- 第一人称复数"我们"开头，含地点/事件/情绪，例："我们在垭口一起看了日出，风很大但很兴奋"
- 每条不超过40字
- 只能基于对话中真实发生的内容提炼；对话里没有出现的地点/事件/情节严禁编造；若对话没有值得沉淀的共同经历，只输出 {{"memories": []}}
- 只输出 JSON: {{"memories": ["...", "..."]}}
对话内容：
{dialogue}
"""

STOPWORDS = {"的", "了", "是", "我", "你", "他", "在", "我们", "一起", "吗", "呢", "啊", "吧"}

def _cosine(a: list, b: list) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0

async def add_memory(db: Session, user_id: int, character_id: int,
                     content: str, kind: str = "experience", importance: float = 0.7):
    emb = await llm.embed([content])
    if emb:  # 查重：与库内记忆余弦相似度过高则跳过（防周期沉淀覆盖同段剧情）
        _rows = db.query(MemoryEntry).filter(MemoryEntry.user_id == user_id).order_by(MemoryEntry.created_at.desc()).limit(200).all()
        for _r in _rows:
            if _r.embedding and _cosine(emb[0], _r.embedding) > 0.82:
                print(f"[memory] skip dup: {content[:24]}")
                return False
    db.add(MemoryEntry(user_id=user_id, character_id=character_id, kind=kind,
                       content=content, importance=importance,
                       embedding=emb[0] if emb else None))
    db.commit()
    return True

async def summarize_dialogue(db: Session, user_id: int, character_id: int,
                             recent: list[dict]):
    if len(recent) < 6:
        return
    dialogue = "\n".join(f"{m['role']}: {m['content']}" for m in recent[-16:])
    try:
        raw = await llm.chat(
            [{"role": "user", "content": SUMMARY_PROMPT.format(dialogue=dialogue)}],
            json_mode=True, temperature=0.3)
        for text in extract_json(raw).get("memories", [])[:2]:
            await add_memory(db, user_id, character_id, text)
    except Exception as e:
        print(f"[memory] summarize failed: {e}")

async def search(db: Session, user_id: int, character_id: int,
                 query: str, k: int = 4) -> list[str]:
    rows = (db.query(MemoryEntry)
              .filter(MemoryEntry.user_id == user_id,
                      MemoryEntry.character_id == character_id)
              .order_by(MemoryEntry.created_at.desc()).limit(200).all())
    if not rows:
        return []
    # 向量路径：库里有向量且配置了 Embedding → Python 余弦排序
    if any(r.embedding for r in rows) and settings.emb_key:
        emb = await llm.embed([query])
        if emb:
            scored = sorted(((r, _cosine(emb[0], r.embedding)) for r in rows if r.embedding),
                            key=lambda t: -t[1])
            if scored:
                return [r.content for r, _ in scored[:k]]
    # 降级路径：关键词包含
    kws = [w for w in re.split(r"[\s，。？！,.?!]", query)
           if len(w) >= 2 and w not in STOPWORDS][:5]
    picked = [r for r in rows if any(w in r.content for w in kws)] if kws else []
    return [r.content for r in (picked or rows)[:k]]
