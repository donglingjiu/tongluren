# -*- coding: utf-8 -*-
"""fix_safety_layer：新建 safety_service + chat_service 三处接入（import/入口/出口）"""
import io, shutil
SVC = r'C:\Users\ghfan\tongluren\backend\app\services\safety_service.py'
CS = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'

# ① 新建 safety_service.py
SAFETY = '''# -*- coding: utf-8 -*-
"""角色口吻的安全护栏（本地词表，零外部依赖）
- check_input：入口侧。命中 BLOCK 返回引导话术，调用方不推进回合、不扣配额、不写记忆
- check_output：出口侧。LLM 回复命中 BLOCK 时替换为引导话术
- 词表扩展原则：BLOCK 只收违法违规与未成年人不宜内容；户外危险行为（夜爬独行等）
  不做拦截——苏晚晴的带队人设本身就是安全劝阻的载体，交给角色演
"""
BLOCK_WORDS = [
    # [MVP示例词表] 上线前按审核规范扩充；支持拼音/变体时改为正则
    "枪支", "毒品", "赌博", "自杀教程", "自杀方法",
]

GUIDE_REPLY = ("（她放下手里的地图，神情认真起来）这个话题我就不接了——"
               "山里夜晚风大，聊点别的吧。你今天走下来，脚和膝盖还好吗？")

def _hit(text: str) -> bool:
    t = (text or "").lower()
    return any(w in t for w in BLOCK_WORDS)

def check_input(text: str):
    """None=放行；str=用该话术替代本次对话（不消耗回合与配额）"""
    return GUIDE_REPLY if _hit(text) else None

def check_output(text: str):
    """None=放行；str=替换 LLM 回复"""
    return GUIDE_REPLY if _hit(text) else None
'''
io.open(SVC, 'w', encoding='utf-8', newline='').write(SAFETY)
print('[OK] ① safety_service.py 新建')

# ② chat_service 三处接入
shutil.copy(CS, CS + '.bak_safety')
t = io.open(CS, encoding='utf-8').read().replace('\r\n', '\n')
def patch(text, name, old, new):
    assert old in text, name + ' 未命中'
    print('[OK]', name)
    return text.replace(old, new, 1)

t = patch(t, '② import 追加 safety_service',
    'from . import memory_service, style_service',
    'from . import memory_service, safety_service, style_service')

# ③ 入口：ch = db.get(...) 之前——命中即返回，不推进回合
t = patch(t, '③ 入口前置检查（不耗回合/配额）',
    '    ch = db.get(Character, conv.character_id)',
    '    _safe = safety_service.check_input(content)\n'
    '    if _safe:  # 安全拦截：不推进回合、不扣配额、不写记忆\n'
    '        return {"scene": "city", "reply": _safe, "choices": [], "mode": "safe",\n'
    '                "turns": conv.total_turns, "chapter_title": "", "chapter_idx": 0,\n'
    '                "affinity": round(conv.affinity, 2), "quota_left": -1}\n'
    '    ch = db.get(Character, conv.character_id)')

# ④ 出口：reply = await llm.chat(msgs) 之后
t = patch(t, '④ 出口检查（LLM 回复复核）',
    '        reply = await llm.chat(msgs)',
    '        reply = await llm.chat(msgs)\n'
    '        reply = safety_service.check_output(reply) or reply')

io.open(CS, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] safety_service 新建 + chat_service 三锚接入（备份 .bak_safety）。重启 uvicorn 生效。')
