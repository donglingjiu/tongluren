# -*- coding: utf-8 -*-
import io, shutil

P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(P, P + '.bak_h4')                       # 修复前快照
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

# ---- H4：删除多余右括号（锚点带上 H3 产物 "}')")，保证唯一性 ----
OLD4 = "/ 100}'), duration: const Duration(seconds: 1))));"
NEW4 = "/ 100}'), duration: const Duration(seconds: 1)));"
if OLD4 in t:
    t = t.replace(OLD4, NEW4, 1)
    print('[OK] H4：删除多余 1 个右括号（1后 4→3）')
elif NEW4 in t:
    print('[SKIP] H4：已修复')
else:
    print('[SKIP] H4：锚点未命中——请贴出 L137 当前完整内容')

# ---- 落盘前自检：打印修复后片段供人工核对括号账 ----
i = t.find('showSnackBar(SnackBar(content: Text(')
if i >= 0:
    print('--- 修复后片段 ---')
    print(t[i:i+240])
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('===== H4 落盘完成 =====')
