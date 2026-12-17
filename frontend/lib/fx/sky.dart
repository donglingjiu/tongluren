// ═══ 同路人 · fx/sky.dart v2 —— 有机化夜空（fBm山脊/波形极光/光锥/月牙/星簇/流星）═══
import 'dart:math' as math;
import 'package:flutter/material.dart';
import '../theme.dart';

class _Star {
  final double dx, dy, r, sp, ph;
  const _Star(this.dx, this.dy, this.r, this.sp, this.ph);
}

List<_Star> _makeStars(int n) {
  int s = 42;
  int rnd() { s = (s * 1103515245 + 12345) & 0x7fffffff; return s; }
  double g() =>
      (rnd() / 0x7fffffff + rnd() / 0x7fffffff + rnd() / 0x7fffffff) / 3 - .5;
  final clusters = [const Offset(.30, .20), const Offset(.62, .34)];
  return List.generate(n, (i) {
    final inCluster = i % 10 < 7;
    final c = clusters[i % clusters.length];
    final dx = inCluster
        ? (c.dx + g() * .12).clamp(0.0, 1.0).toDouble()
        : rnd() / 0x7fffffff;
    final dy = inCluster
        ? (c.dy + g() * .10).clamp(0.0, .62).toDouble()
        : rnd() / 0x7fffffff * .62;
    final r = 0.4 + (rnd() / 0x7fffffff) * (rnd() / 0x7fffffff) * 2.2; // 幂律
    final sp = 0.5 + rnd() / 0x7fffffff * 1.5;
    final ph = rnd() / 0x7fffffff * 6.283;
    return _Star(dx, dy, r, sp, ph);
  });
}

/// fBm 山形：三频正弦叠加（峰谷错落）
double _fbm(double x, double ph) =>
    .5 * math.sin(x * 5.2 + ph) +
    .3 * math.sin(x * 11.7 + ph * 1.7) +
    .2 * math.sin(x * 23.3 + ph * 2.3);

/// 夜空背景 v2：三段天幕 + 星簇闪烁 + 月牙 + 三层fBm山脊 + 地平线雾光 + 暗角
class SkyPainter extends CustomPainter {
  final AppTheme t;
  final double tSec;
  SkyPainter(this.t, this.tSec);

  @override
  void paint(Canvas canvas, Size size) {
    final sky = Offset.zero & size;

    // 三段天幕：顶部深 → 中段 → 地平线微亮
    canvas.drawRect(sky, Paint()
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [
          Color.lerp(t.bg, Colors.black, .18)!,
          t.bg,
          Color.lerp(t.bg, Colors.white, .05)!,
        ],
        stops: const [0, .55, 1],
      ).createShader(sky));

    for (final st in _makeStars(56)) {
      final a = 0.20 + 0.60 * (0.5 + 0.5 * math.sin(tSec * st.sp + st.ph));
      canvas.drawCircle(Offset(st.dx * size.width, st.dy * size.height), st.r,
          Paint()..color = Colors.white.withOpacity(a));
    }

    // 月牙：双圆差集真弧边 + 双层柔晕
    final moonC = Offset(size.width * .78, size.height * .16);
    canvas.drawCircle(moonC, 38, Paint()
      ..color = Colors.white.withOpacity(.05)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 30));
    canvas.drawCircle(moonC, 24, Paint()
      ..color = Colors.white.withOpacity(.10)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 18));
    final outer = Path()
      ..addOval(Rect.fromCircle(center: moonC, radius: 15));
    final inner = Path()
      ..addOval(Rect.fromCircle(
          center: moonC.translate(15 * .38, -15 * .30), radius: 15 * .92));
    canvas.drawPath(
        Path.combine(PathOperation.difference, outer, inner),
        Paint()..color = const Color(0xFFF4F1E4));

    // 三层 fBm 山脊（远/中/近）
    _ridge2(canvas, size, yBase: .82, amp: .055, ph: 1.2,
        color: Color.lerp(t.bg, Colors.white, .05)!);
    _ridge2(canvas, size, yBase: .87, amp: .05, ph: 4.0,
        color: Color.lerp(t.bg, Colors.white, .03)!);
    _ridge2(canvas, size, yBase: .93, amp: .06, ph: 7.5,
        color: Colors.black.withOpacity(.55));

    // 地平线暖雾光（层间空气感）
    final hg = Rect.fromLTWH(0, size.height * .80, size.width, size.height * .06);
    canvas.drawRect(hg, Paint()
      ..color = t.ac.withOpacity(.10)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 16));

    // 暗角
    canvas.drawRect(sky, Paint()
      ..shader = RadialGradient(
        center: const Alignment(0, -0.2),
        radius: 1.25,
        colors: [Colors.transparent, Colors.black.withOpacity(.55)],
        stops: const [.55, 1],
      ).createShader(sky));
  }

  void _ridge2(Canvas c, Size s,
      {required double yBase, required double amp, required double ph,
      required Color color}) {
    final p = Path()..moveTo(0, s.height);
    for (var i = 0; i <= 60; i++) {
      final xn = i / 60;
      final y = yBase * s.height - amp * s.height * _fbm(xn, ph);
      p.lineTo(xn * s.width, y);
    }
    p.lineTo(s.width, s.height);
    p.close();
    c.drawPath(p, Paint()..color = color);
  }

  @override
  bool shouldRepaint(SkyPainter old) => old.tSec != tSec || old.t != t;
}

/// 极光/雾带/光锥 v2（波形光带 · 大blur融边 · 呼吸）
class AuroraPainter extends CustomPainter {
  final AppTheme t;
  final double tSec;
  AuroraPainter(this.t, this.tSec);

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;

    _auroraBand(canvas, size, y0: .10, amp: .045, ph: 0.0,
        color: t.ac, alpha: .17);
    _auroraBand(canvas, size, y0: .17, amp: .055, ph: 2.1,
        color: t.ac2, alpha: .11);

    for (final py in const [.55, .62]) {
      final fx = -w * .2 + (tSec * 8 % (w * .4));
      canvas.drawOval(
          Rect.fromLTWH(fx, h * py, w * 1.4, h * .05),
          Paint()
            ..color = Colors.white.withOpacity(.045)
            ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 26));
    }

    _shaft(canvas, size, cx: .30, ang: .5, wTop: 22, len: 560, ph: 0);
    _shaft(canvas, size, cx: .52, ang: -.6, wTop: 16, len: 560, ph: 2);
  }

  void _auroraBand(Canvas c, Size s,
      {required double y0, required double amp, required double ph,
      required Color color, required double alpha}) {
    final breath = .75 + .25 * math.sin(tSec * .5 + ph);
    double top(double x) =>
        y0 * s.height -
        amp * s.height *
            (.6 * math.sin(x * 4.5 + tSec * .4 + ph) +
             .4 * math.sin(x * 9.1 - tSec * .3 + ph * 2));
    final path = Path()..moveTo(0, top(0));
    for (var i = 1; i <= 24; i++) {
      path.lineTo(i / 24 * s.width, top(i / 24));
    }
    path.lineTo(s.width, y0 * s.height + amp * s.height * 2.6);
    path.lineTo(0, y0 * s.height + amp * s.height * 2.6);
    path.close();
    c.drawPath(path, Paint()
      ..color = color.withOpacity(alpha * breath)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 30));
  }

  void _shaft(Canvas c, Size s,
      {required double cx, required double ang, required double wTop,
      required double len, required double ph}) {
    final breath = .6 + .4 * math.sin(tSec * .7 + ph);
    final x0 = cx * s.width;
    final p = Path()
      ..moveTo(x0 - wTop, -30)
      ..lineTo(x0 + wTop, -30)
      ..lineTo(x0 + math.tan(ang) * len + wTop * .3, len - 30)
      ..lineTo(x0 + math.tan(ang) * len - wTop * .3, len - 30)
      ..close();
    c.drawPath(p, Paint()
      ..color = Colors.white.withOpacity(.06 * breath)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 24));
  }

  @override
  bool shouldRepaint(AuroraPainter old) => old.tSec != tSec || old.t != t;
}

/// 流星：每 7s 一颗，点列渐隐尾迹
class MeteorPainter extends CustomPainter {
  final double tSec;
  MeteorPainter(this.tSec);

  @override
  void paint(Canvas canvas, Size size) {
    const period = 7.0, dur = 1.3;
    final ph = tSec % period;
    if (ph > dur) return;
    final p = ph / dur;
    final dir = const Offset(-0.55, 0.32);
    final dist = math.sqrt(dir.dx * dir.dx + dir.dy * dir.dy);
    final head = Offset(size.width * .74, size.height * .05) +
        dir * (size.width * .9 * p);
    final tailLen = 110.0 * (1 - 0.35 * p);
    for (var i = 0; i < 10; i++) {
      final tt = i / 10;
      final pt = head +
          Offset(-dir.dx / dist, -dir.dy / dist) * (tailLen * tt);
      canvas.drawCircle(pt, 2.0 * (1 - tt) + .3,
          Paint()..color = Colors.white.withOpacity(.75 * (1 - tt)));
    }
    canvas.drawCircle(head, 2.2, Paint()
      ..color = Colors.white.withOpacity(.95)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4));
  }

  @override
  bool shouldRepaint(MeteorPainter old) => old.tSec != tSec;
}
