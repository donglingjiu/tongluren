# -*- coding: utf-8 -*-
"""fix_firefly_gold：ParticleField 加 core/glow 可选色参数 + _FxOverlay 传暖金"""
import io, shutil

PT = r'C:\Users\ghfan\tongluren\frontend\lib\fx\particles.dart'
RP = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(PT, PT + '.bak_gold'); shutil.copy(RP, RP + '.bak_gold')
t = io.open(PT, encoding='utf-8').read()

def patch(text, name, old, new):
    assert old in text, name + ' 未命中: ' + old[:60]
    print('[OK]', name)
    return text.replace(old, new, 1)

# ① 构造签名 + ② 字段声明
t = patch(t, '① 构造签名加 core/glow',
    'this.count = 85});',
    'this.count = 85, this.core, this.glow});')
t = patch(t, '② 字段声明',
    'final int count;',
    'final int count;\n  final Color? core; // 萤火核心色（默认白）\n  final Color? glow; // 外晕色（默认主题ac）')

# ③ State→Painter 透传
t = patch(t, '③ 透传',
    'tick: _c),',
    'tick: _c, core: widget.core, glow: widget.glow),')

# ④ _PPainter 字段 + 构造
t = patch(t, '④a painter字段',
    'final Animation<double> tick;',
    'final Animation<double> tick;\n  final Color? core;\n  final Color? glow;')
t = patch(t, '④b painter构造',
    'required this.tick,',
    'required this.tick, this.core, this.glow,')

# ⑤ 四处颜色（外晕加浓、核心可覆色）
t = patch(t, '⑤a 大光斑外晕 .12→.20',
    't.ac.withOpacity(.12)', '(glow ?? t.ac).withOpacity(.20)')
t = patch(t, '⑤b 大光斑核心 .20→.30',
    'Colors.white.withOpacity(.20)', '(core ?? Colors.white).withOpacity(.30)')
t = patch(t, '⑤c 萤火外晕 .10→.18',
    't.ac.withOpacity(.10)', '(glow ?? t.ac).withOpacity(.18)')
t = patch(t, '⑤d 萤火核心可覆色',
    'Colors.white.withOpacity(a)', '(core ?? Colors.white).withOpacity(a)')
io.open(PT, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] particles.dart 七处落盘')

r = io.open(RP, encoding='utf-8').read()
assert 'ParticleField(mode: PMode.firefly, count: 60)' in r
r = r.replace('ParticleField(mode: PMode.firefly, count: 60)',
              'ParticleField(mode: PMode.firefly, count: 60, core: Color(0xFFFFD9A0), glow: Color(0xFFF0A35E))', 1)
io.open(RP, 'w', encoding='utf-8', newline='').write(r)
print('[OK] read_page _FxOverlay 传暖金核心+篝火橙晕')
print('[DONE] 金色萤火针落盘（.bak_gold）。flutter build web 后刷新验收。')
