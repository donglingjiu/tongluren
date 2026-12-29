# -*- coding: utf-8 -*-
import io
"""inspect_fx：Phase 2 接线侦察——fx三件全文/read_page import与quota行/StarField签名"""
BASE = r'C:\Users\ghfan\tongluren\frontend\lib'

for rel in [r'\fx\backdrop.dart', r'\fx\particles.dart', r'\fx\sky.dart']:
    lines = io.open(BASE + rel, encoding='utf-8').read().splitlines()
    print(f'===== {rel} 共 {len(lines)} 行 =====')
    for i, l in enumerate(lines, 1):
        print(f'{i}: {l}')

rp = io.open(BASE + r'\pages\read_page.dart', encoding='utf-8').read().splitlines()
print('===== read_page L1-26（import 区——fx 接线点） =====')
for j in range(0, 26):
    print(f'{j+1}: {rp[j]}')
print('===== read_page L130-157（_send 尾段——scene/quota 更新行守卫锚） =====')
for j in range(129, 157):
    print(f'{j+1}: {rp[j]}')

wd = io.open(BASE + r'\design_system\widgets.dart', encoding='utf-8').read().splitlines()
print('===== widgets.dart StarField 签名段 =====')
for i, l in enumerate(wd, 1):
    if 'class StarField' in l or 'StarField(' in l:
        for j in range(max(0, i-2), min(i+14, len(wd))):
            print(f'L{j+1}: {wd[j]}')
        print('---')
