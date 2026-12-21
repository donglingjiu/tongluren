import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import '../design_system/tokens.dart';
import '../design_system/widgets.dart';

/// 启动序列 v3：rotateY 仅作用于封面（修复整体翻头消失）
class BookIntroPage extends StatefulWidget {
  const BookIntroPage({super.key});
  @override
  State<BookIntroPage> createState() => _BookIntroPageState();
}

class _BookIntroPageState extends State<BookIntroPage> with TickerProviderStateMixin {
  late final AnimationController _m;
  String _title = '';
  String _preface = '';

  @override
  void initState() {
    super.initState();
    _m = AnimationController(vsync: this, duration: const Duration(milliseconds: 6000))..forward();
    _loadMeta();
  }

  Future<void> _loadMeta() async {
    try {
      final r = await http.get(Uri.parse('http://127.0.0.1:8000/api/script/meta')).timeout(const Duration(seconds: 5));
      final d = json.decode(r.body) as Map<String, dynamic>;
      if (!mounted) return;
      setState(() {
        _title = (d['title'] as String?) ?? '';
        _preface = ((d['preface'] as String?) ?? '').replaceAll(r'\n', '\n');
      });
    } catch (_) {
      // 断网兜底文案兜住，动画照常
    }
  }

  double _seg(double v, double a, double b) => ((v - a) / (b - a)).clamp(0.0, 1.0);

  void _skip() {
    if (_m.value < 0.72) _m.value = 0.72;
  }

  void _toToc() => Navigator.of(context).pushReplacementNamed('/toc');

  @override
  void dispose() {
    _m.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final preface = _preface.isEmpty
        ? '山一直都在。\n有人为风景去，有人为忘掉什么去。\n苏晚晴只说：到了山顶，风会把答案吹给你。'
        : _preface;
    final title = _title.isEmpty ? '武功山·同路人' : _title;
    return Scaffold(
      backgroundColor: AppColors.night,
      body: GestureDetector(
        onTap: _skip,
        child: AnimatedBuilder(
          animation: _m,
          builder: (context, _) {
            final v = _m.value;
            final fly = Curves.easeInOutCubic.transform(_seg(v, 0.06, 0.46));
            final glow = Curves.easeOut.transform(_seg(v, 0.44, 0.62));
            final flipP = Curves.easeInOut.transform(_seg(v, 0.62, 0.76));
            final prefaceT = _seg(v, 0.76, 0.98);
            final fx = -0.45 * (1 - fly);
            final fy = -0.35 * (1 - fly);
            final scale = 0.18 + 0.82 * fly;
            return Stack(children: [
              Positioned.fill(child: StarField(t: AlwaysStoppedAnimation(v))),
              Align(
                alignment: Alignment(fx, fy),
                child: Transform(
                  alignment: Alignment.center,
                  transform: Matrix4.identity()
                    ..setEntry(3, 2, 0.0022)
                    ..scale(scale),
                  child: Opacity(
                    opacity: (0.15 + 0.85 * fly).clamp(0.0, 1.0),
                    child: BookBody(
                      flip: (flipP * 1.5).clamp(0.0, 1.0),
                      inner: _innerPage(preface, prefaceT),
                      cover: Transform(
                        alignment: Alignment.centerLeft,
                        transform: Matrix4.identity()
                          ..setEntry(3, 2, 0.0022)
                          ..rotateY(flipP * -3.14 * 0.5),
                        child: _cover(glow, title),
                      ),
                    ),
                  ),
                ),
              ),
              if (prefaceT >= 0.99)
                Positioned(
                  left: 0, right: 0, bottom: 24,
                  child: Center(child: Text('轻触任意处可回看入场',
                      style: TextStyle(color: AppColors.goldDim.withOpacity(0.5), fontSize: 11))),
                ),
            ]);
          },
        ),
      ),
    );
  }

  Widget _cover(double glow, String title) {
    final chars = title.split('');
    return Container(
      width: AppDimens.bookW,
      height: AppDimens.bookH,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(10),
        gradient: const LinearGradient(
            begin: Alignment.topLeft, end: Alignment.bottomRight,
            colors: [AppColors.leatherA, AppColors.leatherB]),
        border: Border.all(color: AppColors.gold.withOpacity(0.85), width: 1.2),
        boxShadow: [BoxShadow(color: AppColors.gold.withOpacity(0.18 * glow), blurRadius: 44, spreadRadius: 8)],
      ),
      child: Stack(children: [
        Positioned.fill(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Container(
              decoration: BoxDecoration(
                border: Border.all(color: AppColors.gold.withOpacity(0.35), width: 0.8),
                borderRadius: BorderRadius.circular(6),
              ),
            ),
          ),
        ),
        Center(
          child: Opacity(
            opacity: 0.5 * glow,
            child: Container(
              width: 10, height: 10,
              transform: Matrix4.identity()..rotateZ(0.785),
              decoration: BoxDecoration(border: Border.all(color: AppColors.gold)),
            ),
          ),
        ),
        Column(mainAxisAlignment: MainAxisAlignment.center, children: [
          Row(mainAxisAlignment: MainAxisAlignment.center, children: [
            for (var i = 0; i < chars.length; i++)
              Opacity(
                opacity: (glow * chars.length - i).clamp(0.0, 1.0),
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 3),
                  child: Text(chars[i],
                      style: const TextStyle(fontSize: 30, fontWeight: FontWeight.w700, color: AppColors.gold, letterSpacing: 2)),
                ),
              ),
          ]),
          const SizedBox(height: 22),
          Opacity(opacity: glow, child: Container(width: 64, height: 1, color: AppColors.gold.withOpacity(0.6))),
          const SizedBox(height: 20),
          Opacity(opacity: glow, child: const Text('苏晚晴 · 剧本志',
              style: TextStyle(fontSize: 11, color: AppColors.goldDim, letterSpacing: 3))),
        ]),
      ]),
    );
  }

  Widget _innerPage(String preface, double t) {
    final paras = preface.split('\n');
    return Container(
      width: AppDimens.bookW,
      height: AppDimens.bookH,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(10),
        gradient: const LinearGradient(colors: [AppColors.parchmentA, AppColors.parchmentB]),
        border: Border.all(color: AppColors.gold, width: 1),
      ),
      padding: const EdgeInsets.fromLTRB(AppDimens.padPage, 34, AppDimens.padPage, 26),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Text('序',
            style: TextStyle(fontSize: AppDimens.titleSize, color: AppColors.inkDeep, fontWeight: FontWeight.w600)),
        const SizedBox(height: 16),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            for (var i = 0; i < paras.length; i++)
              Opacity(
                opacity: ((t * (paras.length + 1)) - i).clamp(0.0, 1.0),
                child: Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: Text(paras[i],
                      style: const TextStyle(fontSize: AppDimens.bodySize, height: AppDimens.bodyHeight, color: AppColors.ink)),
                ),
              ),
          ]),
        ),
        Opacity(
          opacity: t >= 0.98 ? 1.0 : 0.0,
          child: GoldOutlineButton(text: '翻 开 目 录', onTap: _toToc),
        ),
      ]),
    );
  }
}