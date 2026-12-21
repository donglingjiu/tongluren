import 'package:flutter/material.dart';
import '../design_system/tokens.dart';
import '../design_system/widgets.dart';

/// 角色册：书页语言延续 + 角色大卡（LobeChat Agents 市场同构）+ 互动入口
class RolePage extends StatefulWidget {
  const RolePage({super.key});
  @override
  State<RolePage> createState() => _RolePageState();
}

class _RolePageState extends State<RolePage> {
  static const List<Map<String, dynamic>> _roles = [
    {
      'name': '苏晚晴',
      'tag': '同路人',
      'intro': '山一直都在。她说，到了山顶，风会把答案吹给你。',
      'hero': '/heroes/su_city.png',
      'affinity': 0.0,
    },
  ];

  void _start(String name) {
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        content: Text('$name 的互动对话通道将在阅读页接入对话引擎后开启（M4/M5）')));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.night,
      body: Stack(children: [
        Positioned.fill(child: StarField(t: AlwaysStoppedAnimation(0.4))),
        Center(
          child: Container(
            margin: const EdgeInsets.symmetric(horizontal: 24, vertical: 44),
            constraints: const BoxConstraints(maxWidth: 640),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(12),
              gradient: const LinearGradient(
                  begin: Alignment.topCenter, end: Alignment.bottomCenter,
                  colors: [AppColors.parchmentA, AppColors.parchmentB]),
              border: Border.all(color: AppColors.gold, width: 1.1),
              boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.45), blurRadius: 40, offset: const Offset(0, 10))],
            ),
            child: Column(children: [
              Container(
                padding: const EdgeInsets.fromLTRB(28, 24, 28, 12),
                child: Column(children: [
                  Row(children: [
                    IconButton(
                        icon: const Icon(Icons.arrow_back, color: AppColors.goldDim, size: 22),
                        onPressed: () => Navigator.of(context).pop(),
                        padding: EdgeInsets.zero,
                        constraints: const BoxConstraints()),
                    const Spacer(),
                    const Text('角 色 册',
                        style: TextStyle(fontSize: 22, fontWeight: FontWeight.w600, color: AppColors.inkDeep, letterSpacing: 10)),
                    const Spacer(),
                    const SizedBox(width: 22),
                  ]),
                  const SizedBox(height: 12),
                  Row(children: [
                    Expanded(child: Container(height: 0.8, color: AppColors.gold.withOpacity(0.5))),
                    Container(width: 7, height: 7, margin: const EdgeInsets.symmetric(horizontal: 10), transform: Matrix4.identity()..rotateZ(0.785), decoration: BoxDecoration(border: Border.all(color: AppColors.gold))),
                    Expanded(child: Container(height: 0.8, color: AppColors.gold.withOpacity(0.5))),
                  ]),
                ]),
              ),
              Expanded(
                child: ListView(
                  padding: const EdgeInsets.fromLTRB(24, 10, 24, 16),
                  children: [
                    for (final r in _roles) _roleCard(r),
                    const SizedBox(height: 10),
                    _placeholderCard(),
                  ],
                ),
              ),
              Container(
                padding: const EdgeInsets.fromLTRB(24, 6, 24, 20),
                child: GoldOutlineButton(text: '返 回 目 录', onTap: () => Navigator.of(context).pop()),
              ),
            ]),
          ),
        ),
      ]),
    );
  }

  Widget _roleCard(Map<String, dynamic> r) {
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: AppColors.gold.withOpacity(0.6)),
        color: AppColors.parchmentA.withOpacity(0.5),
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        SizedBox(
          height: 190,
          width: double.infinity,
          child: Image.network('http://127.0.0.1:8000${r['hero']}',
              fit: BoxFit.cover,
              errorBuilder: (_, __, ___) => Container(
                  color: AppColors.parchmentB,
                  child: const Center(child: Text('立绘加载中', style: TextStyle(color: AppColors.inkDeep)))),
          ),
        ),
        Padding(
          padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              Text(r['name'] as String,
                  style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700, color: AppColors.inkDeep)),
              const SizedBox(width: 10),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                decoration: BoxDecoration(border: Border.all(color: AppColors.goldDim.withOpacity(0.8))),
                child: Text(r['tag'] as String,
                    style: const TextStyle(fontSize: 10, color: AppColors.inkDeep, letterSpacing: 3)),
              ),
            ]),
            const SizedBox(height: 8),
            Text(r['intro'] as String,
                style: const TextStyle(fontSize: 13, height: 1.75, color: AppColors.ink)),
            const SizedBox(height: 12),
            Row(children: [
              const Text('好感度', style: TextStyle(fontSize: 11, color: AppColors.goldDim)),
              const SizedBox(width: 8),
              Expanded(
                child: Stack(children: [
                  Container(height: 4, decoration: BoxDecoration(color: AppColors.parchmentB, borderRadius: BorderRadius.circular(2))),
                  FractionallySizedBox(
                    widthFactor: (r['affinity'] as double).clamp(0.0, 1.0),
                    child: Container(height: 4, decoration: BoxDecoration(color: AppColors.gold, borderRadius: BorderRadius.circular(2))),
                  ),
                ]),
              ),
              const SizedBox(width: 8),
              Text('${((r['affinity'] as double) * 100).round()}%',
                  style: const TextStyle(fontSize: 11, color: AppColors.goldDim)),
            ]),
            const SizedBox(height: 14),
            SizedBox(
              width: double.infinity,
              child: GoldOutlineButton(text: '开 始 互 动', onTap: () => _start(r['name'] as String)),
            ),
          ]),
        ),
      ]),
    );
  }

  Widget _placeholderCard() {
    return Container(
      height: 84,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: AppColors.goldDim.withOpacity(0.4)),
      ),
      child: const Center(child: Text('更 多 角 色 · 敬 请 期 待',
          style: TextStyle(fontSize: 13, color: AppColors.goldDim, letterSpacing: 4))),
    );
  }
}