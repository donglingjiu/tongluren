"""创新点②：语言风格同化
三阶段融合度：<0.35 独立期 / <0.65 渗透期 / >=0.65 同化期
合规：总开关 user.style_sync_on，用户可随时关闭
"""
from sqlalchemy.orm import Session
from ..models import StyleCard
from .llm_client import llm, extract_json

EXTRACT_PROMPT = """分析以下用户发言，输出结构化语言风格卡（严格JSON，只依据实际出现的特征）：
{{
  "catchphrases": ["口头禅1", "口头禅2"],
  "tone": "语气特征，如：儿化音多，北京口语 / 温和口语",
  "sentence_len": "偏短句，平均约N字 / 偏长句",
  "punctuation": "标点习惯，如：少用句号，多用…和！！",
  "dialect": "方言特征，无则填'普通话'"
}}
用户发言：
{dialogue}
"""

def compute_fusion(affinity: float, turns: int) -> float:
    return round(min(0.9, 0.10 + 0.35 * affinity + min(turns, 300) / 300 * 0.45), 2)

def _stage_rule(fusion: float) -> str:
    if fusion < 0.35:
        return "阶段一·独立期：保持你自己的说话方式，暂不模仿用户。"
    if fusion < 0.65:
        return "阶段二·渗透期：每3~4轮自然地用一次对方的口头禅，开始出现对方语气词，但你的人格立场不变。"
    return "阶段三·同化期：明显带对方的口头禅、儿化音/方言词、句长与标点习惯，读起来'越来越像对方'——但你仍保留自己的记忆、立场和户外专业知识。"

def build_style_prompt(card_data: dict | None, fusion: float) -> str:
    if not card_data:
        return ""
    lines = [f"【语言风格同化 · 相似度{int(fusion * 100)}%】", _stage_rule(fusion)]
    if card_data.get("catchphrases"):
        lines.append("对方口头禅（按阶段密度自然使用，勿堆砌）：" +
                     "、".join(card_data["catchphrases"][:8]))
    for key, label in [("tone", "语气"), ("sentence_len", "句长"),
                       ("punctuation", "标点"), ("dialect", "方言")]:
        if card_data.get(key):
            lines.append(f"{label}：{card_data[key]}")
    lines.append("约束：口语自然融入，禁止每句都模仿；对方没说过的词不要用。")
    return "\n".join(lines)

def get_latest_card(db: Session, user_id: int) -> StyleCard | None:
    return (db.query(StyleCard)
              .filter(StyleCard.user_id == user_id)
              .order_by(StyleCard.version.desc(), StyleCard.id.desc())
              .first())

async def extract_and_save(db: Session, user_id: int,
                           recent: list[dict], turns_snapshot: int):
    user_lines = [m["content"] for m in recent if m.get("role") == "user"]
    if len(user_lines) < 5:
        return None
    dialogue = "\n".join(user_lines[-30:])[-3000:]
    try:
        raw = await llm.chat(
            [{"role": "user", "content": EXTRACT_PROMPT.format(dialogue=dialogue)}],
            json_mode=True, temperature=0.2)
        data = extract_json(raw)
        if not data:
            return None
        old = get_latest_card(db, user_id)
        card = StyleCard(user_id=user_id, data=data,
                         version=(old.version + 1) if old else 1,
                         turns_snapshot=turns_snapshot)
        db.add(card)
        db.commit()
        return card
    except Exception as e:
        print(f"[style] extract failed: {e}")
        return None
