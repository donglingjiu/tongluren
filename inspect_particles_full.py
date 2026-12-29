# -*- coding: utf-8 -*-
"""inspect_particles_full：firefly 渲染段逐字锚（L100-142）+ ParticleField 构造签名"""
import io
FE = r'C:\Users\ghfan\tongluren\frontend\lib'
pt = io.open(FE + r'\fx\particles.dart', encoding='utf-8').read().splitlines()
for a, b, tag in [(1, 40, '构造签名/PMode'), (100, 142, 'firefly 渲染段')]:
    print(f'===== L{a}-{b}（{tag}） =====')
    for j in range(a-1, min(b, len(pt))):
        print(f'{j+1}: {pt[j]}')
