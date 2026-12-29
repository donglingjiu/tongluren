"""灌入示范剧情线：里程碑骨架 + options分支 + memory_text锚点
用法: .\.venv\Scripts\python.exe scripts\add_storyline.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.database import SessionLocal, Base, engine
from app.models import StoryNode

LINE = "wugong"  # 武功山三日徒步线
NODES = [
    {"node_key": "n1_start", "title": "萍乡火车站·初遇",
     "content": "清晨的萍乡站出口，他背着鼓鼓的登山包张望队伍，看到你时挥了挥手。今天的目标：反穿龙山村上金顶，夜宿山顶。",
     "options": [{"label": "主动打招呼介绍自己", "next": "n2_meet"},
                 {"label": "先检查装备再说话", "next": "n2_meet"}],
     "memory_text": "我们在萍乡火车站初遇，约定结伴反穿武功山", "is_end": False},
    {"node_key": "n2_meet", "title": "龙山村·进山口",
     "content": "山路起点是一段陡峭石阶，雾气很重。他递给你一根竹杖：'前段最难，一起慢慢走。'",
     "options": [{"label": "接受竹杖一起出发", "next": "n3_ridge"},
                 {"label": "婉拒，用自己的登山杖", "next": "n3_ridge"}],
     "memory_text": "我们在龙山村进山口互相打气，开始第一段爬升", "is_end": False},
    {"node_key": "n3_ridge", "title": "发云界·垭口午餐",
     "content": "垭口风大，云海从山谷翻涌上来。你们分食一包压缩饼干，他讲了上次淋成落汤鸡的经历。",
     "options": [{"label": "分享自己的旅途糗事", "next": "n4_camp"},
                 {"label": "安静看云海", "next": "n4_camp"}],
     "memory_text": "我们在发云界垭口分食饼干看云海，聊了各自的旅途糗事", "is_end": False},
    {"node_key": "n4_camp", "title": "金顶·扎营与篝火",
     "content": "帐篷搭好，篝火燃起，远处有人弹吉他唱民谣。今晚的约定：凌晨四点起来看日出。",
     "options": [{"label": "定闹钟，互道晚安", "next": "n5_sunrise"},
                 {"label": "围着篝火多聊一会儿", "next": "n5_sunrise"}],
     "memory_text": "我们在金顶一起扎营烤火，约好凌晨四点看日出", "is_end": False},
    {"node_key": "n5_sunrise", "title": "金顶·日出",
     "content": "凌晨的金顶零下三度。太阳从云海尽头跳出来的那一刻，他把热姜茶递到你手里。",
     "options": [{"label": "对他说这次旅行最难忘的瞬间", "next": "n6_end"},
                 {"label": "拍照发朋友圈并@他", "next": "n6_end"}],
     "memory_text": "我们在金顶一起看了日出，风很大但很兴奋", "is_end": False},
    {"node_key": "n6_end", "title": "下山·终点不是结束",
     "content": "回到山脚，他说：'下一座山，还一起吗？'",
     "options": [], "memory_text": "我们走完了武功山全程，约定下一座山再见", "is_end": True},
]

def main():
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        exist = db.query(StoryNode).filter(StoryNode.line_key == LINE).count()
        if exist:
            print(f"剧情线 {LINE} 已存在 {exist} 个节点，跳过（重复执行安全）")
            return
        for n in NODES:
            db.add(StoryNode(line_key=LINE, **n))
        db.commit()
        print(f"OK：剧情线 {LINE} 已写入 {len(NODES)} 个里程碑节点")
    finally:
        db.close()

if __name__ == "__main__":
    main()