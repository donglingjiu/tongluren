# -*- coding: utf-8 -*-
import io
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
tc = io.open(p, encoding='utf-8').read()
old = "    db.flush()  # autoflush=False，必须 flush 否则 LLM 看不到刚发的消息"
new = "    db.commit()  # SQLite 单写锁：user 消息立刻落盘并释放写锁，LLM 调用期间不持锁（防并发 database is locked）"
n = tc.count(old)
print('HITS=', n)
if n == 1:
    tc = tc.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='').write(tc)
    print('PATCHED OK')
else:
    print('ABORT - check indent/comment')
