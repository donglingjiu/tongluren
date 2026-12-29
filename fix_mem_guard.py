# -*- coding: utf-8 -*-
import io
p = r'C:\Users\ghfan\tongluren\backend\app\services\memory_service.py'
tc = io.open(p, encoding='utf-8').read()
old1 = '- 每条不超过40字\n- 只输出 JSON: {{"memories": ["...", "..."]}}'
new1 = ('- 每条不超过40字\n'
        '- 只能基于对话中真实发生的内容提炼；对话里没有出现的地点/事件/情节严禁编造；'
        '若对话没有值得沉淀的共同经历，只输出 {{"memories": []}}\n'
        '- 只输出 JSON: {{"memories": ["...", "..."]}}')
n1 = tc.count(old1)
print('patch1 HITS=', n1)

p2 = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
tc2 = io.open(p2, encoding='utf-8').read()
old2 = '    reply = await llm.chat(msgs)'
new2 = ('    try:\n'
        '        reply = await llm.chat(msgs)\n'
        '    except Exception:\n'
        '        conv.total_turns += 1\n'
        '        db.commit()\n'
        '        raise')
n2 = tc2.count(old2)
print('patch2 HITS=', n2)

if n1 == 1 and n2 == 1:
    io.open(p, 'w', encoding='utf-8', newline='').write(tc.replace(old1, new1))
    io.open(p2, 'w', encoding='utf-8', newline='').write(tc2.replace(old2, new2))
    print('PATCHED OK x2')
else:
    print('ABORT')
