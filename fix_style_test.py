# -*- coding: utf-8 -*-
"""fix_style_test：style_extract_interval 50->15（测试期）+ L10 死注释改写"""
import io, shutil

# 锚1：config.py interval 50 -> 15（[TEMP] 标记，验证后改回）
P_CFG = r'C:\Users\ghfan\tongluren\backend\app\config.py'
shutil.copy(P_CFG, P_CFG + '.bak_styletest')
t = io.open(P_CFG, encoding='utf-8').read().replace('\r\n', '\n')
OLD1 = 'style_extract_interval: int = 50'
NEW1 = 'style_extract_interval: int = 15  # [TEMP] 测试期15，验证风格链后改回50'
assert OLD1 in t, '锚1 未命中'
t = t.replace(OLD1, NEW1, 1)
print('[OK] 锚1：interval 50 -> 15（[TEMP]）')
io.open(P_CFG, 'w', encoding='utf-8', newline='').write(t)

# 锚2：chat_service.py L10 死注释改写（两创新点定性归位）
P_CS = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(P_CS, P_CS + '.bak_comment')
t2 = io.open(P_CS, encoding='utf-8').read().replace('\r\n', '\n')
OLD2 = '# memory_service / style_service 已随风格同化重构移除 (MVP)'
NEW2 = '# memory_service（创新点①共同经历记忆）/ style_service（创新点②语言风格同化）——主链路活模块'
assert OLD2 in t2, '锚2 未命中'
t2 = t2.replace(OLD2, NEW2, 1)
print('[OK] 锚2：L10 死注释 -> 准确定性')
io.open(P_CS, 'w', encoding='utf-8', newline='').write(t2)
print('[DONE] 双文件落盘（备份 .bak_styletest / .bak_comment）。重启 uvicorn 生效。')
