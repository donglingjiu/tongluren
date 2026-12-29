# -*- coding: utf-8 -*-
import io
"""inspect_ui3：read_page 剩余段——build/_top/_stream/choices渲染/composer 锚位"""
rp = io.open(r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart', encoding='utf-8').read().splitlines()
for a, b, tag in [(157, 254, 'build/_stream/_typing/_nameplate'),
                  (300, 354, 'composer/choices 渲染')]:
    print(f'===== L{a}-{b}（{tag}） =====')
    for j in range(a-1, min(b, len(rp))):
        print(f'{j+1}: {rp[j]}')
