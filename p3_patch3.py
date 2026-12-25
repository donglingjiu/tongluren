# -*- coding: utf-8 -*-
"""p3_patch3：L112 safe 模式 scene 修复（先侦察函数签名，有 _round 才替换）"""
import io, re, shutil
p = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(p, p + '.bak_safe')
t = io.open(p, encoding='utf-8').read()
i = t.find('return {"scene": "city", "reply": _safe')
if i < 0:
    print('[SKIP] L112 形态未找到（可能已改）')
else:
    head = t[max(0,i-500):i]
    print('===== L112 前文 500 字（看函数签名） =====')
    print(head)
    if '_round' in head:
        t = t[:i] + t[i:].replace('return {"scene": "city", "reply": _safe',
                                  'return {"scene": _chapter_scene(_rid_of(_round)), "reply": _safe', 1)
        io.open(p, 'w', encoding='utf-8').write(t)
        print('[OK] safe 响应 scene 已改章级推导')
    else:
        print('[SKIP] 函数签名无 _round —— 贴上方现场，按真实参数改')
