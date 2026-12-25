# -*- coding: utf-8 -*-
"""p3_fixmount：嵌套 if 块级重建 + no-cache 在位确认"""
import io, shutil
p = r'C:\Users\ghfan\tongluren\backend\app\main.py'
shutil.copy(p, p + '.bak_fm')
t = io.open(p, encoding='utf-8').read()
lines = t.splitlines()
idx = [i for i, l in enumerate(lines) if 'if (WEB_DIR / "heroes")' in l]
if idx:
    i0 = idx[0]
    i1 = max(i for i, l in enumerate(lines) if '[warn]' in l and i > i0)
    CLEAN = ['if (WEB_DIR / "heroes").is_dir():',
             '    app.mount("/heroes", StaticFiles(directory=WEB_DIR / "heroes"), name="heroes")',
             'else:',
             '    print("[warn] web/heroes 缺失——立绘通道暂关（服务照常启动）")']
    lines[i0:i1+1] = CLEAN
    io.open(p, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(f'[OK] mount 块已重建为干净 4 行（原 L{i0+1}-L{i1+1}）')
else:
    print('[SKIP] 无 is_dir 块')
print('[确认] no-cache:', '[OK] 已在位' if '_p3_nocache' in t else '[缺] 需补')
