// ═══ 同路人 · fx/particles.dart v2 —— 幂律粒子/大光斑景深/萤火呼吸 ═══
import 'dart:math' as math;
import 'package:flutter/material.dart';
import '../theme.dart';

enum PMode { fall, rise, firefly }

class _P {
  double x, y, vx, vy, r, ph;
  _P(this.x, this.y, this.vx, this.vy, this.r, this.ph);
}

class ParticleField extends StatefulWidget {
  final PMode mode;
  final int count;
  final Color? core; // 萤火核心色（默认白）
  final Color? glow; // 外晕色（默认主题ac）
  const ParticleField({super.key, this.mode = PMode.firefly, this.count = 85, this.core, this.glow});
  @override
  State<ParticleField> createState() => _ParticleFieldState();
}

class _ParticleFieldState extends State<ParticleField>
    with SingleTickerProviderStateMixin {
  late final AnimationController _c;
  final List<_P> _ps = [];
  final List<_P> _blobs = [];   // 大光斑（景深层）
  final math.Random _rd = math.Random(7);

  _P _spawn([bool fromEdge = false]) {
    return _P(
      _rd.nextDouble(),
      fromEdge ? -0.05 : _rd.nextDouble(),
      (_rd.nextDouble() - .5) * .0006,
      switch (widget.mode) {
        PMode.fall => .0004 + _rd.nextDouble() * .0007,
        PMode.rise => -(.0003 + _rd.nextDouble() * .0006),
        PMode.firefly => (_rd.nextDouble() - .5) * .0004,
      },
      0.5 + _rd.nextDouble() * _rd.nextDouble() * 2.4, // 幂律
      _rd.nextDouble() * 6.283,
    );
  }

  _P _blob() => _P(_rd.nextDouble(), _rd.nextDouble(),
      (_rd.nextDouble() - .5) * .00015,
      .00006 + _rd.nextDouble() * .00006,
      2.6 + _rd.nextDouble() * 2.2, _rd.nextDouble() * 6.283);

  @override
  void initState() {
    super.initState();
    for (var i = 0; i < widget.count; i++) {
      _ps.add(_spawn());
    }
    for (var i = 0; i < 6; i++) {
      _blobs.add(_blob());
    }
    _c = AnimationController(vsync: this, duration: const Duration(days: 1))
      ..addListener(_tick)
      ..forward();
  }

  void _step(_P p) {
    p.x += p.vx;
    p.y += p.vy;
    if (widget.mode == PMode.firefly) {
      p.x += math.sin(_c.value * 800 + p.ph) * .0006;
      p.y += math.sin(_c.value * 550 + p.ph) * .0003;
    }
    if (p.y > 1.05 || p.y < -.05 || p.x < -.05 || p.x > 1.05) {
      final np = widget.mode == PMode.firefly ? _blob() : _spawn(true);
      if (_blobs.contains(p)) {
        p..x = np.x..y = np.y..vy = np.vy..r = np.r..ph = np.ph;
      } else {
        p..x = np.x..y = np.y..vx = np.vx..vy = np.vy..r = np.r..ph = np.ph;
      }
    }
  }

  void _tick() {
    for (final p in _ps) {
      _step(p);
    }
    for (final b in _blobs) {
      _step(b);
    }
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final t = themes[themeIndex.value];
    final sz = MediaQuery.of(context).size;
    return CustomPaint(
      painter: _PPainter(
          ps: _ps, blobs: _blobs, t: t, mode: widget.mode,
          w: sz.width, h: sz.height, tick: _c, core: widget.core, glow: widget.glow),
      child: const SizedBox.expand(),
    );
  }
}

class _PPainter extends CustomPainter {
  final List<_P> ps, blobs;
  final AppTheme t;
  final PMode mode;
  final double w, h;
  final Animation<double> tick;
  final Color? core;
  final Color? glow;
  _PPainter({
    required this.ps, required this.blobs, required this.t,
    required this.mode, required this.w, required this.h, required this.tick, this.core, this.glow,
  }) : super(repaint: tick);

  @override
  void paint(Canvas canvas, Size size) {
    for (final b in blobs) {
      final c = Offset(b.x * w, b.y * h);
      canvas.drawCircle(c, b.r * 2.6, Paint()
        ..color = (glow ?? t.ac).withOpacity(.20)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 9));
      canvas.drawCircle(c, b.r, Paint()..color = (core ?? Colors.white).withOpacity(.30));
    }
    for (final p in ps) {
      final c = Offset(p.x * w, p.y * h);
      canvas.drawCircle(c, p.r * 2.4, Paint()
        ..color = (glow ?? t.ac).withOpacity(.18)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4));
      final a = mode == PMode.firefly
          ? .40 + .30 * math.sin(tick.value * 600 + p.ph)
          : .75;
      canvas.drawCircle(c, p.r,
          Paint()..color = (core ?? Colors.white).withOpacity(a));
    }
  }

  @override
  bool shouldRepaint(_PPainter old) => false;
}
