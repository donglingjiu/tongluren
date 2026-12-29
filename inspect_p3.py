# -*- coding: utf-8 -*-
"""P3 锚点侦察：打印所有补丁锚点的行号+内容"""
import io, re, os
BASE = r'C:\Users\ghfan\tongluren'
TARGETS = {
    'api.py':              (os.path.join(BASE, r'backend\app\api.py'),
                            ['@router', 'def send_message', '502', 'def get_current_user', 'import', 'messages']),
    'chat_service.py':     (os.path.join(BASE, r'backend\app\services\chat_service.py'),
                            ['def send_message', 'return', 'total_turns', 'affinity', 'HTTPException', '502']),
    'script_service.py':   (os.path.join(BASE, r'backend\app\services\script_service.py'),
                            ['def ', 'choices', 'effect', 'affinity']),
    'read_page.dart':      (os.path.join(BASE, r'frontend\lib\read_page.dart'),
                            ['……', 'actions', 'AppBar', 'choice', 'Choice', 'affinity', 'onLongPress', 'add(']),
    'script.json':         (os.path.join(BASE, r'backend\data\script.json'),
                            ['帐囧', '帐']),
}
for name, (path, keys) in TARGETS.items():
    print('=' * 70)
    print('FILE:', name)
    if not os.path.exists(path):
        print('  !! 文件不存在:', path); continue
    lines = io.open(path, encoding='utf-8').read().splitlines()
    for kw in keys:
        hits = [(i + 1, l) for i, l in enumerate(lines) if kw in l]
        if hits:
            for ln, txt in hits[:6]:
                print(f'  [{kw}] {ln}: {txt.strip()[:120]}')
        else:
            print(f'  [{kw}] -- 无命中 --')
