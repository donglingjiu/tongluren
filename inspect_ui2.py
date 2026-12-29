# -*- coding: utf-8 -*-
"""inspect_ui2：接线点全侦——路由/_send的scene处理/_item分支/fx接口/组件库/书籍页"""
import io, os
BASE = r'C:\Users\ghfan\tongluren\frontend\lib'
for rel in [r'\app.dart', r'\main.dart', r'\theme.dart',
            r'\design_system\tokens.dart', r'\design_system\widgets.dart',
            r'\fx\backdrop.dart']:
    lines = io.open(BASE + rel, encoding='utf-8').read().splitlines()
    print(f'===== {rel} 共 {len(lines)} 行 =====')
    for i, l in enumerate(lines, 1):
        print(f'{i}: {l}')

# read_page 的 _send 与 _item 全文（scene 处理 + kind 分支确认）
rp = io.open(BASE + r'\pages\read_page.dart', encoding='utf-8').read().splitlines()
print('===== read_page L118-156（_send：scene 是否驱动背景） =====')
for j in range(117, 156):
    print(f'{j+1}: {rp[j]}')
print('===== read_page L255-300（_item：四分支全貌） =====')
for j in range(254, 300):
    print(f'{j+1}: {rp[j]}')

# fx 两件 + 书籍两页只拉签名与关键行（省篇幅）
for rel, kws in [(r'\fx\particles.dart', ['class ', 'Widget ', 'double ']),
                 (r'\fx\sky.dart', ['class ', 'Widget ', 'double ']),
                 (r'\pages\book_intro_page.dart', ['class ', 'Widget ', 'Navigator', 'push']),
                 (r'\pages\book_toc_page.dart', ['class ', 'Widget ', 'Navigator', 'push']),
                 (r'\pages\home_page.dart', ['class ', 'Widget ', 'Navigator', 'chat', 'read'])]:
    lines = io.open(BASE + rel, encoding='utf-8').read().splitlines()
    print(f'===== {rel} 关键行（共 {len(lines)} 行） =====')
    for i, l in enumerate(lines, 1):
        if any(k in l for k in kws):
            print(f'L{i}: {l.strip()[:100]}')
