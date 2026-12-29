# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'C:\Users\ghfan\tongluren\backend\tongluren.db')
cur = con.cursor()
rows = cur.execute("""SELECT id, role, substr(content,1,30), created_at
                      FROM messages WHERE conversation_id=53
                      ORDER BY id""").fetchall()
for r in rows:
    print(r)
dup = cur.execute("""SELECT content, COUNT(*) c FROM messages
                     WHERE conversation_id=53 AND role='scene'
                     GROUP BY content HAVING c>1""").fetchall()
print('SCENE重复:', dup)
