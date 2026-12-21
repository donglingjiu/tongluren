import 'dart:math';
import 'package:flutter/material.dart';
import 'tokens.dart';

/// 星空氛围层：固定 seed 星点 + sin 闪烁 + 底部雾气
class StarField extends StatelessWidget {
  final Animation<double> t;
  const StarField({super.key, required this.t});
  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: t,
      builder: (context, _) => CustomPaint(
        painter: _StarPainter(t.value),
        child: Container(
          decoration: BoxDecoration(
            gradient: RadialGradient(
              center: const Alignment(0, 1.2),
              radius: 1.2,
              colors: [AppColors.gold.withOpacity(0.06), Colors.transparent],
            ),
          ),
        ),
      ),
    );
  }
}

class _StarPainter extends CustomPainter {
  final double t;
  _StarPainter(this.t);
  @override
  void paint(Canvas canvas, Size size) {
    final rng = Random(7);
    final paint = Paint()..color = Colors.white;
    for (var i = 0; i < 90; i++) {
      final x = rng.nextDouble() * size.width;
      final y = rng.nextDouble() * size.height * 0.85;
      final base = 0.25 + rng.nextDouble() * 0.5;
      final tw = base * (0.55 + 0.45 * sin(t * 6.28 + i * 1.7));
      canvas.drawCircle(
          Offset(x, y),
          0.6 + rng.nextDouble() * 1.1,
          paint..color = Colors.white.withOpacity(tw.clamp(0.0, 1.0)));
    }
  }
  @override
  bool shouldRepaint(covariant _StarPainter old) => old.t != t;
}

/// 书实体：底影 + 页缘厚度 + 书脊 + 内页 + 封面（五层堆叠）
class BookBody extends StatelessWidget {
  final Widget cover;
  final Widget? inner;
  final double flip;
  const BookBody({super.key, required this.cover, this.inner, this.flip = 0});
  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: AppDimens.bookW,
      height: AppDimens.bookH,
      child: Stack(clipBehavior: Clip.none, children: [
        Positioned(
          bottom: -18,
          left: 16,
          right: 16,
          child: Container(
            height: 26,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(100),
              boxShadow: [
                BoxShadow(color: Colors.black.withOpacity(0.55), blurRadius: 34, spreadRadius: 6)
              ],
            ),
          ),
        ),
        Positioned(
          right: -6, top: 6, bottom: 6, width: 8,
          child: Column(
            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
            children: List.generate(5, (_) => Container(height: 1, color: AppColors.parchmentB.withOpacity(0.5))),
          ),
        ),
        Positioned(
          left: 0, top: 0, bottom: 0, width: 14,
          child: Container(
            decoration: BoxDecoration(
              borderRadius: const BorderRadius.horizontal(left: Radius.circular(10)),
              gradient: LinearGradient(
                begin: Alignment.centerLeft,
                end: Alignment.centerRight,
                colors: [Colors.black.withOpacity(0.55), Colors.transparent],
              ),
            ),
          ),
        ),
        if (inner != null) Positioned.fill(child: Opacity(opacity: flip, child: inner!)),
        Positioned.fill(child: cover),
      ]),
    );
  }
}

/// 烫金描边按钮（书页风，替代实底色块）
class GoldOutlineButton extends StatelessWidget {
  final String text;
  final VoidCallback onTap;
  const GoldOutlineButton({super.key, required this.text, required this.onTap});
  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        borderRadius: BorderRadius.circular(30),
        onTap: onTap,
        child: Container(
          height: 44,
          alignment: Alignment.center,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(30),
            border: Border.all(color: AppColors.gold, width: 1.1),
          ),
          child: Text(text, style: const TextStyle(color: AppColors.gold, fontSize: 14, letterSpacing: 6)),
        ),
      ),
    );
  }
}
/// 阅读设置弹层（羊皮纸底部面板）——选择状态 M5 接 Provider 持久化
void showReaderSettings(BuildContext context) {
  int theme = 0, size = 1, page = 0;
  showModalBottomSheet(
    context: context,
    backgroundColor: AppColors.parchmentA,
    shape: const RoundedRectangleBorder(
      borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      side: BorderSide(color: AppColors.gold),
    ),
    builder: (sheetCtx) => StatefulBuilder(
      builder: (sheetCtx, setSheet) => Padding(
        padding: const EdgeInsets.fromLTRB(24, 18, 24, 22),
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Expanded(child: Container(height: 0.8, color: AppColors.gold.withOpacity(0.5))),
            Container(width: 7, height: 7, margin: const EdgeInsets.symmetric(horizontal: 10), transform: Matrix4.identity()..rotateZ(0.785), decoration: BoxDecoration(border: Border.all(color: AppColors.gold))),
            Expanded(child: Container(height: 0.8, color: AppColors.gold.withOpacity(0.5))),
          ]),
          const SizedBox(height: 12),
          const Center(child: Text('阅 读 设 置', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w600, color: AppColors.inkDeep, letterSpacing: 8))),
          const SizedBox(height: 16),
          const Text('主 题', style: TextStyle(fontSize: 12, color: AppColors.goldDim, letterSpacing: 4)),
          const SizedBox(height: 8),
          Row(children: [
            for (var i = 0; i < 3; i++)
              Expanded(child: GestureDetector(
                onTap: () => setSheet(() => theme = i),
                child: Container(
                  height: 44, margin: const EdgeInsets.symmetric(horizontal: 5),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(color: theme == i ? AppColors.gold : AppColors.goldDim.withOpacity(0.5), width: theme == i ? 2 : 1),
                    gradient: [const LinearGradient(colors: [AppColors.parchmentA, AppColors.parchmentB]), const LinearGradient(colors: [AppColors.leatherA, AppColors.leatherB]), const LinearGradient(colors: [Color(0xFFDDE7DC), Color(0xFFC9D6C8)])][i],
                  ),
                  child: Center(child: Text(['羊皮纸', '暗夜', '青竹'][i], style: TextStyle(fontSize: 12, color: i == 1 ? AppColors.gold : AppColors.inkDeep))),
                ),
              )),
          ]),
          const SizedBox(height: 14),
          const Text('字 号', style: TextStyle(fontSize: 12, color: AppColors.goldDim, letterSpacing: 4)),
          const SizedBox(height: 8),
          Row(children: [
            for (var i = 0; i < 3; i++)
              Expanded(child: GestureDetector(
                onTap: () => setSheet(() => size = i),
                child: Container(
                  height: 38, margin: const EdgeInsets.symmetric(horizontal: 5),
                  alignment: Alignment.center,
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(19),
                    border: Border.all(color: size == i ? AppColors.gold : AppColors.goldDim.withOpacity(0.5), width: size == i ? 2 : 1),
                  ),
                  child: Text(['小', '中', '大'][i], style: const TextStyle(fontSize: 13, color: AppColors.inkDeep)),
                ),
              )),
          ]),
          const SizedBox(height: 14),
          const Text('翻 页', style: TextStyle(fontSize: 12, color: AppColors.goldDim, letterSpacing: 4)),
          const SizedBox(height: 8),
          Row(children: [
            for (var i = 0; i < 3; i++)
              Expanded(child: GestureDetector(
                onTap: () => setSheet(() => page = i),
                child: Container(
                  height: 38, margin: const EdgeInsets.symmetric(horizontal: 5),
                  alignment: Alignment.center,
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(19),
                    border: Border.all(color: page == i ? AppColors.gold : AppColors.goldDim.withOpacity(0.5), width: page == i ? 2 : 1),
                  ),
                  child: Text(['仿真', '滑动', '滚动'][i], style: const TextStyle(fontSize: 13, color: AppColors.inkDeep)),
                ),
              )),
          ]),
          const SizedBox(height: 20),
          SizedBox(width: double.infinity, child: GoldOutlineButton(text: '完 成', onTap: () => Navigator.of(sheetCtx).pop())),
        ]),
      ),
    ),
  );
}