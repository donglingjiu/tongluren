# -*- coding: utf-8 -*-
import io, json, os
B = r'C:\Users\ghfan\tongluren\backend\app'
data = json.load(io.open(os.path.join(B, 'data', 'script.json'), encoding='utf-8-sig'))
eps = data['episodes']
print('=== EP2（山中首日）rounds 全文 ===')
ep2 = eps[1]
print('rounds keys:', list(ep2.get('rounds', {}).keys()))
for k, v in ep2.get('rounds', {}).items():
    print(f"round {k}: type={v.get('type')} | text={str(v.get('text',''))[:36]} | reply={str(v.get('reply',''))[:36]}")
print('rpe:', data.get('rpe') or data.get('rounds_per_episode'))
print('=== chat_service：_director / narration / total_turns 全命中行 ===')
cs = io.open(os.path.join(B, 'services', 'chat_service.py'), encoding='utf-8').read()
for i, l in enumerate(cs.splitlines(), 1):
    s = l.strip()
    if any(w in l for w in ('total_turns', '_director', 'rounds', 'narration', "role='scene'", 'role="scene"', 'add(Message')):
        print(f'{i}: {s[:130]}')
