# -*- coding: utf-8 -*-
import io, re, shutil
"""fix_readpage_vn2b：五针重跑——③正则整段捕获_bgMap；①②③SKIP幂等可重跑"""
P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(P, P + '.bak_vn2b')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

def patch(text, name, old, new):
    assert old in text, name + ' 未命中: ' + old[:60]
    print('[OK]', name)
    return text.replace(old, new, 1)

# ① fx/theme import（SKIP 幂等）
if "import '../fx/sky.dart';" not in t:
    t = patch(t, '① fx/theme import',
        "import '../design_system/widgets.dart';",
        "import '../design_system/widgets.dart';\n"
        "import '../fx/sky.dart';\n"
        "import '../fx/particles.dart';\n"
        "import '../theme.dart';")
else:
    print('[SKIP] ① fx import 已在')

# ② quota 守卫（SKIP 幂等）
OLD_Q = "if (d['quota_left'] is num) _quota = (d['quota_left'] as num).toInt();"
if OLD_Q in t:
    t = patch(t, '② quota_left >= 0 守卫', OLD_Q,
        "final _q = d['quota_left']; if (_q is num && _q >= 0) _quota = _q.toInt();")
else:
    print('[SKIP] ② 守卫已在')

# ③ 正则整段捕获 _bgMap（不再猜格式）
m = re.search(r"_bgMap\s*=\s*\{[^}]*\}", t)
assert m, '③ _bgMap 字面量未找到'
seg = m.group(0)
print('[DUMP] _bgMap 原文 >>>', seg)
if "'camp'" in seg:
    print('[SKIP] ③ camp/night 已在')
else:
    core = seg[:-1].rstrip()
    if not core.endswith(','):
        core += ','
    core += " 'camp': 'assets/bg/camp.jpg', 'night': 'assets/bg/night.jpg'}"
    t = t.replace(seg, core, 1)
    print('[OK] ③ _bgMap 补键（camp/night）')

# ④ 动态定位：遮罩行 → 上溯 Positioned.fill → 前插 _FxOverlay
lines = t.splitlines()
idx = next(i for i, l in enumerate(lines) if 'withOpacity(0.15)' in l and 'withOpacity(0.5)' in l)
j = idx
while 'Positioned.fill' not in lines[j]:
    j -= 1
indent = lines[j][:len(lines[j]) - len(lines[j].lstrip())]
lines.insert(j, indent + 'const Positioned.fill(child: _FxOverlay()),')
t = '\n'.join(lines)
print('[OK] ④ _FxOverlay 插入背景与遮罩之间')

# ⑤ 文件尾追加 _FxOverlay（极光/流星/萤火60——透明画不盖场景图）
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
print('[OK] ⑤ _FxOverlay 组件追加')

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 五针落盘（备份 .bak_vn2b）。热重启生效。')
