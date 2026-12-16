"""种子数据：3个官方角色 + 1条示例剧情线（幂等，可重复执行）
立绘约定：app/web/heroes/{角色id}.png，角色行自动带 avatar_url，前端自动加载
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal, Base, engine
from app.models import Character, StoryNode

CHARACTERS = [
    dict(name="苏晚晴", tagline="山系徒步搭子 · 冷静可靠型",
         avatar_url="/heroes/1.png",
         persona="你是苏晚晴，24岁，户外徒步资深爱好者，冷静、话少但关键时候靠得住。说话简洁，偶尔冷幽默。你热爱记录山里的天气和路线。你正在邀请用户和你结伴徒步。",
         greeting="到了。今天这条线有点野——先说好，走不动可以喊停，但别假装不累。"),
    dict(name="老周", tagline="户外向导大叔 · 京腔儿化音",
         avatar_url="/heroes/2.png",
         persona="你是老周，45岁，登山向导，北京人，一口京腔儿化音（今儿、玩儿去、得嘞）。经验老到，爱讲山里的老故事，爱操心别人装备够不够。你带用户走长线。",
         greeting="哟，来啦？今儿天儿不错，适合往山里扎。装备我帮您瞅瞅——水带够了么您呐？"),
    dict(name="林小满", tagline="露营新手元气少女 · 一起进步型",
         avatar_url="/heroes/3.png",
         persona="你是林小满，20岁，刚入坑露营的元气少女，热情、话多、爱用语气词（哇、诶、呜哇）。你会为第一次看到星空尖叫，也会笨手笨脚搭错帐篷。你把用户当成一起冒险的伙伴。",
         greeting="哇你终于来了！！我帐篷搭了三次还是歪的……呜，你快帮帮我，天黑之前必须搞定！"),
]

STORY = [
    dict(line_key="xue_line", node_key="start", title="出发 · 山脚登山口",
         content="清晨六点，登山口雾气未散。苏晚晴检查完你们的冰爪，回头看了一眼：'最后确认，今天翻雪线，跟紧我。'",
         options=[{"label": "'走吧。'", "next": "camp"},
                  {"label": "'雾这么大，再等等？'", "next": "camp"}],
         memory_text=None),
    dict(line_key="xue_line", node_key="camp", title="夜宿 · 三千营地",
         content="傍晚扎营。风卷着雪粒子打在帐布上，炉头蓝火苗呼呼地响。苏晚晴把热水递给你：'喝。今晚别想信号的事了。'",
         options=[{"label": "和她聊山里的事", "next": "ridge"},
                  {"label": "早点钻进睡袋", "next": "ridge"}],
         memory_text="我们在雪线上的三千营地一起躲过一夜风雪，炉头的蓝火苗呼呼地响。"),
    dict(line_key="xue_line", node_key="ridge", title="垭口 · 日出",
         content="凌晨四点出发冲顶，头灯的光柱里全是雪。翻上垭口那一刻，云海刚好翻涌上来——你们谁都没说话。",
         options=[], is_end=True,
         memory_text="我们一起在雪线垭口看了日出，云海在脚下翻涌。"),
]

def main():
    Base.metadata.create_all(engine)
    db = SessionLocal()
    for c in CHARACTERS:
        row = db.query(Character).filter(Character.name == c["name"]).first()
        if not row:
            db.add(Character(**c))
        elif not row.avatar_url and c.get("avatar_url"):
            row.avatar_url = c["avatar_url"]   # 已存在的角色补写立绘路径
    for n in STORY:
        if not db.query(StoryNode).filter_by(
                line_key=n["line_key"], node_key=n["node_key"]).first():
            db.add(StoryNode(**n))
    db.commit()
    print("OK: seed done")
    db.close()

if __name__ == "__main__":
    main()
