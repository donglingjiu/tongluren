# -*- coding: utf-8 -*-
import io
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
tc = io.open(p, encoding='utf-8').read()

P2 = [
# 针1 import
("""from .llm_client import llm""",
 """from .llm_client import llm
from . import memory_service, style_service"""),
# 针2 短路三行 -> 记忆检索 + 风格注入
("""    memories = []
    fusion = 0.0
    style_prompt = \"\"""",
 """    try:
        memories = await memory_service.search(db, user.id, conv.character_id, content)
    except Exception:
        memories = []
    _card = style_service.get_latest_card(db, user.id)
    if conv.style_sync_on and _card is not None:
        fusion = style_service.compute_fusion(conv.affinity, conv.total_turns)
        style_prompt = style_service.build_style_prompt(_card.data, fusion)
    else:
        fusion = 0.0
        style_prompt = \"\""""),
# 针3 记忆沉淀触发
("""    if False:  # memory Down (MVP)
        pass""",
 """    if conv.total_turns % settings.memory_summary_interval == 0:
        try:
            await memory_service.summarize_dialogue(db, user.id, conv.character_id, recent)
        except Exception as _me:
            print("memory summarize error:", _me)"""),
# 针4 风格提取触发
("""    if False:  # style line deleted
        pass""",
 """    if conv.style_sync_on and conv.total_turns % settings.style_extract_interval == 0:
        try:
            await style_service.extract_and_save(db, conv.user_id, recent, conv.total_turns)
        except Exception as _se:
            print("style extract error:", _se)"""),
]

ok = True
for i, (o, n) in enumerate(P2, 1):
    k = tc.count(o)
    print('patch%d HITS=' % i, k)
    if k != 1:
        ok = False
if ok:
    for o, n in P2:
        tc = tc.replace(o, n)
    io.open(p, 'w', encoding='utf-8', newline='').write(tc)
    print('PATCHED OK x4')
else:
    print('ABORT')
