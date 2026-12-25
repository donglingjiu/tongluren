# -*- coding: utf-8 -*-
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
