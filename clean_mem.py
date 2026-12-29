# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'C:\Users\ghfan\tongluren\backend\tongluren.db')
cur = con.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print('TABLES:', tables)
mem = next((t for t in tables if 'memory' in t.lower()), None)
print('MEM_TABLE:', mem)
if mem:
    print('--- ALL MEMORIES ---')
    for rid, c in cur.execute('SELECT id, content FROM ' + mem + ' ORDER BY id'):
        print(rid, '|', c)
    cur.execute("DELETE FROM " + mem + " WHERE content LIKE '%山顶看日出%' OR content LIKE '%凌晨四点%'")
    con.commit()
    print('DELETED:', cur.rowcount)
    print('--- REMAINING ---')
    for rid, c in cur.execute('SELECT id, content FROM ' + mem + ' ORDER BY id'):
        print(rid, '|', c)
con.close()
