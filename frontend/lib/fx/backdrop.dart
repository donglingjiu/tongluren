// ═══ 同路人 · fx/backdrop.dart —— 常驻夜空背景（全部页面共享）═══
import 'dart:async';
import 'package:flutter/material.dart';
import 'sky.dart';
import 'particles.dart';
import '../theme.dart';

class Backdrop extends StatefulWidget {
  final Widget child;
  const Backdrop({super.key, required this.child});
  @override
  State<Backdrop> createState() => _BackdropState();
}

class _BackdropState extends State<Backdrop> {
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
      Positioned.fill(
        child: CustomPaint(
          painter: SkyPainter(themes[themeIndex.value], _t),
          child: const SizedBox.expand(),
        ),
      ),
      Positioned.fill(
        child: CustomPaint(
          painter: AuroraPainter(themes[themeIndex.value], _t),
          child: const SizedBox.expand(),
        ),
      ),
      Positioned.fill(
        child: CustomPaint(
          painter: MeteorPainter(_t),
          child: const SizedBox.expand(),
        ),
      ),
      const Positioned.fill(
        child: ParticleField(mode: PMode.firefly, count: 85),
      ),
      Positioned.fill(child: widget.child),
    ]);
  }
}
