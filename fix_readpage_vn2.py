# -*- coding: utf-8 -*-
"""fix_readpage_vn2：五针——fx import/quota守卫/_FxOverlay组件/build插层/_bgMap补键"""
import io, shutil
P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(P, P + '.bak_vn2')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

def patch(text, name, old, new):
    assert old in text, name + ' 未命中: ' + old[:60]
    print('[OK]', name)
    return text.replace(old, new, 1)

# ① import 三行（fx 两个 + theme）
t = patch(t, '① fx/theme import',
    "import '../design_system/widgets.dart';",
    "import '../design_system/widgets.dart';\n"
    "import '../fx/sky.dart';\n"
    "import '../fx/particles.dart';\n"
    "import '../theme.dart';")

# ② quota 守卫（堵 -1 显示 bug）
t = patch(t, '② quota_left >= 0 守卫',
    "if (d['quota_left'] is num) _quota = (d['quota_left'] as num).toInt();",
    "final _q = d['quota_left']; if (_q is num && _q >= 0) _quota = _q.toInt();")

# ③ _bgMap 补 camp/night 两键
t = patch(t, '③ _bgMap 补键（camp/night 点亮）',
    "'assets/bg/mountain.jpg'}",
    "'assets/bg/mountain.jpg', 'camp': 'assets/bg/camp.jpg', 'night': 'assets/bg/night.jpg'}")

# ④ build 插氛围层：动态定位遮罩行 → 上溯 Positioned.fill → 前插 _FxOverlay
lines = t.splitlines()
idx = next(i for i, l in enumerate(lines) if 'withOpacity(0.15)' in l and 'withOpacity(0.5)' in l)
j = idx
while 'Positioned.fill' not in lines[j]:
    j -= 1
indent = lines[j][:len(lines[j]) - len(lines[j].lstrip())]
lines.insert(j, indent + 'const Positioned.fill(child: _FxOverlay()),')
print('[OK] ④ _FxOverlay 插入背景图与遮罩之间')
t = '\n'.join(lines)

# ⑤ 文件尾追加 _FxOverlay 组件（极光/流星/萤火——透明画，不盖场景图）
FX = '''
/// 氛围叠加层：极光/流星/萤火（透明画，叠于场景图之上；SkyPainter 不透明故不叠）
class _FxOverlay extends StatefulWidget {
  const _FxOverlay();
  @override
  State<_FxOverlay> createState() => _FxOverlayState();
}

class _FxOverlayState extends State<_FxOverlay> {
  Timer? _tm;
  double _t = 0;
  @override
  void initState() {
    super.initState();
    _tm = Timer.periodic(const Duration(milliseconds: 100), (_) {
      if (mounted) setState(() => _t += .1);
    });
  }
  @override
  void dispose() {
    _tm?.cancel();
    super.dispose();
  }
  @override
  Widget build(BuildContext context) {
    return Stack(children: [
      CustomPaint(
          painter: AuroraPainter(themes[themeIndex.value], _t),
          child: const SizedBox.expand()),
      CustomPaint(painter: MeteorPainter(_t), child: const SizedBox.expand()),
      const Positioned.fill(
          child: ParticleField(mode: PMode.firefly, count: 60)),
    ]);
  }
}
'''
t = t + FX
print('[OK] ⑤ _FxOverlay 组件追加（萤火 85→60 减量保性能）')

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 五针落盘（备份 .bak_vn2）。热重启生效。')
