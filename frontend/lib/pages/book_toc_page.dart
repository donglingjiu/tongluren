import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import '../design_system/tokens.dart';
import '../design_system/widgets.dart';

/// 目录页 v2：羊皮纸书页容器 + 艺术章号 + 菱形花线 + 场景徽章
class BookTocPage extends StatefulWidget {
  const BookTocPage({super.key});
  @override
  State<BookTocPage> createState() => _BookTocPageState();
}

class _BookTocPageState extends State<BookTocPage> {
  String _title = '武功山·同路人';
  List<Map<String, dynamic>> _chapters = [];
  bool _loading = true;
  String _err = '';

  static const List<String> _fallbackIntro = [
    '夜雨将至，她把登山杖塞进包里——这场同行从一次装备检查开始。',
    '绝望坡的长台阶上，风把云吹成海。第一次落差，从脚步声开始。',
    '篝火、星空、三年前的往事——山顶之夜，故事才讲到一半。',
  ];

  String _sceneName(String s) {
    switch (s) {
      case 'city':
        return '城 市';
      case 'mountain':
        return '山 道';
      case 'campfire':
        return '篝 火';
      default:
        return s.toUpperCase();
    }
  }

  String _numCn(int i) {
    const nums = ['壹', '贰', '叁', '肆', '伍', '陆', '柒', '捌', '玖', '拾'];
    return i >= 1 && i <= 10 ? nums[i - 1] : '$i';
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final r = await http.get(Uri.parse('http://127.0.0.1:8000/api/script/meta')).timeout(const Duration(seconds: 5));
      final d = json.decode(r.body) as Map<String, dynamic>;
      if (!mounted) return;
      setState(() {
        _title = (d['title'] as String?) ?? _title;
        _chapters = ((d['chapters'] as List?) ?? []).cast<Map<String, dynamic>>();
        _loading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _err = '目录加载失败，请确认后端已启动';
        _loading = false;
      });
    }
  }

  void _back() => Navigator.of(context).pushReplacementNamed('/intro');

  void _open(int id, String scene) {
    Navigator.of(context).pushNamed('/read', arguments: {'id': id, 'scene': scene});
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
              boxShadow: [
                BoxShadow(color: Colors.black.withOpacity(0.45), blurRadius: 40, offset: const Offset(0, 10))
              ],
            ),
            child: Column(children: [
              _header(),
              Expanded(child: _body()),
              _footer(),
            ]),
          ),
        ),
      ]),
    );
  }

  Widget _header() => Container(
        padding: const EdgeInsets.fromLTRB(28, 24, 28, 12),
        child: Column(children: [
          Row(children: [
            IconButton(
                icon: const Icon(Icons.arrow_back, color: AppColors.goldDim, size: 22),
                onPressed: _back,
                padding: EdgeInsets.zero,
                constraints: const BoxConstraints()),
            const Spacer(),
            const Text('目 录',
                style: TextStyle(fontSize: 22, fontWeight: FontWeight.w600, color: AppColors.inkDeep, letterSpacing: 10)),
            const Spacer(),
            const SizedBox(width: 22),
          ]),
          const SizedBox(height: 12),
          Row(children: [
            Expanded(child: Container(height: 0.8, color: AppColors.gold.withOpacity(0.5))),
            Container(
                width: 7, height: 7,
                margin: const EdgeInsets.symmetric(horizontal: 10),
                transform: Matrix4.identity()..rotateZ(0.785),
                decoration: BoxDecoration(border: Border.all(color: AppColors.gold))),
            Expanded(child: Container(height: 0.8, color: AppColors.gold.withOpacity(0.5))),
          ]),
        ]),
      );

  Widget _body() {
    if (_loading) return const Center(child: CircularProgressIndicator(color: AppColors.goldDim));
    if (_err.isNotEmpty) return Center(child: Text(_err, style: const TextStyle(color: AppColors.inkDeep)));
    return ListView.separated(
      padding: const EdgeInsets.fromLTRB(24, 10, 24, 16),
      itemCount: _chapters.length,
      separatorBuilder: (_, __) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 3),
        child: Center(
          child: Opacity(
            opacity: 0.55,
            child: Container(
                width: 5, height: 5,
                transform: Matrix4.identity()..rotateZ(0.785),
                decoration: BoxDecoration(border: Border.all(color: AppColors.goldDim))),
          ),
        ),
      ),
      itemBuilder: (context, i) {
        final ch = _chapters[i];
        final id = (ch['id'] as num?)?.toInt() ?? (i + 1);
        final name = (ch['title'] as String?) ?? '第 $id 章';
        final scene = (ch['scene'] as String?) ?? 'city';
        final beats = (ch['beats'] as num?)?.toInt() ?? 3;
        final intro = (ch['intro'] as String?) ?? '';
        final text = intro.isEmpty ? _fallbackIntro[(id - 1).clamp(0, _fallbackIntro.length - 1)] : intro;
        return _chapterCard(id, name, scene, beats, text);
      },
    );
  }

  Widget _chapterCard(int id, String name, String scene, int beats, String text) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        borderRadius: BorderRadius.circular(8),
        onTap: () => _open(id, scene),
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: AppColors.gold.withOpacity(0.55)),
            gradient: LinearGradient(colors: [
              AppColors.parchmentA.withOpacity(0.6),
              AppColors.parchmentB.withOpacity(0.35),
            ]),
          ),
          child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            SizedBox(
              width: 56,
              child: Column(children: [
                Text(_numCn(id),
                    style: const TextStyle(fontSize: 34, fontWeight: FontWeight.w600, color: AppColors.gold, height: 1.0)),
                const SizedBox(height: 6),
                Container(width: 26, height: 1, color: AppColors.gold.withOpacity(0.6)),
                const SizedBox(height: 6),
                const Text('章',
                    style: TextStyle(fontSize: 11, color: AppColors.goldDim, letterSpacing: 4)),
              ]),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Row(children: [
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                    decoration: BoxDecoration(border: Border.all(color: AppColors.goldDim.withOpacity(0.8))),
                    child: Text(_sceneName(scene),
                        style: const TextStyle(fontSize: 10, color: AppColors.inkDeep, letterSpacing: 3)),
                  ),
                  const SizedBox(width: 8),
                  Text('$beats 拍', style: const TextStyle(fontSize: 11, color: AppColors.goldDim)),
                ]),
                const SizedBox(height: 8),
                Text(name,
                    style: const TextStyle(fontSize: 21, fontWeight: FontWeight.w700, color: AppColors.inkDeep)),
                const SizedBox(height: 6),
                Text(text,
                    style: const TextStyle(fontSize: 13, height: 1.75, color: AppColors.ink)),
              ]),
            ),
          ]),
        ),
      ),
    );
  }

  Widget _footer() => Container(
        padding: const EdgeInsets.fromLTRB(24, 6, 24, 20),
        child: Row(children: [
          Expanded(child: GoldOutlineButton(text: '角 色 册', onTap: () => Navigator.of(context).pushNamed('/role'))),
          const SizedBox(width: 14),
          Expanded(child: GoldOutlineButton(text: '阅 读 设 置', onTap: () => showReaderSettings(context))),
        ]),
      );
}