# -*- coding: utf-8 -*-
"""fix_campfire_key：_bgMap['campfire'] 重指 camp.jpg（新篝火营地夜景）"""
import io, shutil
P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(P, P + '.bak_camp')
t = io.open(P, encoding='utf-8').read()
OLD = "'campfire': 'assets/bg/campfire.jpg'"
assert OLD in t, '锚未命中: ' + OLD
t = t.replace(OLD, "'campfire': 'assets/bg/camp.jpg'", 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[OK] campfire 键 -> camp.jpg（第3章/roam 篝火场景点亮新图）')
