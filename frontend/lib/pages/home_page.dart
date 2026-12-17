// ═══ 同路人 · 首页 —— /home 聚合渲染（继续旅程 rail + 统计 + 新旅程 + 共同经历）═══
import 'package:flutter/material.dart';
import '../api.dart';
import '../theme.dart';

class HomePage extends StatefulWidget {
  const HomePage({super.key});
  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  Map<String, dynamic>? _home;
  int? _quotaLeft;
  String? _err;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (!Api.isAuthed) { try { await Api.init(); } catch (_) {} }
    setState(() { _loading = true; _err = null; });
    try {
      final h = await Api.home();
      int? q;
      try {
        final qq = await Api.quota();
        q = qq['quota_left'] as int?;
      } catch (_) {}
      if (!mounted) return;
      setState(() { _home = h; _quotaLeft = q; _loading = false; });
    } catch (e) {
      if (!mounted) return;
      setState(() { _err = e.toString(); _loading = false; });
    }
  }

  Widget _secT(String s) => Padding(
        padding: const EdgeInsets.fromLTRB(4, 22, 4, 10),
        child: Row(children: [
          Text(s, style: const TextStyle(
              fontSize: 12, letterSpacing: 6, color: Color(0xFF7F8BA0))),
          const SizedBox(width: 12),
          Expanded(child: Container(height: 1,
              decoration: BoxDecoration(
                gradient: LinearGradient(colors: [
                  Colors.white.withOpacity(.14), Colors.transparent])),
            )),
        ]),
      );

  @override
  Widget build(BuildContext context) {
    final ac = themes[themeIndex.value].ac;
    if (_loading) {
      return const Center(child: CircularProgressIndicator(strokeWidth: 2));
    }
    if (_err != null) {
      return Center(child: Column(mainAxisSize: MainAxisSize.min, children: [
        Text('后端未连接\n$_err',
            textAlign: TextAlign.center,
            style: const TextStyle(color: Colors.white54, fontSize: 12)),
        const SizedBox(height: 14),
        OutlinedButton(onPressed: _load, child: const Text('重试')),
      ]));
    }
    final h = _home!;
    final active = (h['active'] as List?) ?? [];
    final fresh = (h['fresh'] as List?) ?? [];
    final mems = (h['recent_memories'] as List?) ?? [];
    final totals = (h['totals'] as Map?) ?? {};

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(16, 20, 16, 24),
        children: [
          // 顶栏余量（对标 #quota）
          Text(_quotaLeft != null ? '今日余量 $_quotaLeft 轮' : '无限对话',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 11, letterSpacing: 2,
                  color: Colors.white.withOpacity(.45))),
          _secT('继 续 旅 程'),
          if (active.isEmpty)
            const Text('还没有同路人——去下方挑一位，或到「角色」翻翻看。',
                style: TextStyle(fontSize: 12,
                    fontStyle: FontStyle.italic, color: Color(0xFF6D7890)))
          else
            SizedBox(
              height: 236,
              child: ListView.separated(
                scrollDirection: Axis.horizontal,
                itemCount: active.length,
                separatorBuilder: (_, __) => const SizedBox(width: 12),
                itemBuilder: (_, i) {
                  final a = Map<String, dynamic>.from(active[i] as Map);
                  final set = (a['avatar_set'] as Map?) ?? {};
                  final img = (set['city'] ?? (set.isNotEmpty
                      ? set.values.first : a['avatar_url']))?.toString() ?? '';
                  final aff = (a['affinity'] as num?)?.toDouble() ?? 0;
                  return Container(
                    width: 158,
                    decoration: BoxDecoration(
                      color: Colors.white.withOpacity(.05),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(color: Colors.white.withOpacity(.10))),
                    padding: const EdgeInsets.all(8),
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        ClipRRect(
                          borderRadius: BorderRadius.circular(9),
                          child: img.isEmpty
                              ? Container(height: 140, color: Colors.white10)
                              : Image.network(Api.hero(img),
                                  height: 140, width: double.infinity,
                                  fit: BoxFit.cover, alignment: Alignment.topCenter,
                                  errorBuilder: (_, __, ___) =>
                                      Container(height: 140, color: Colors.white10)),
                        ),
                        const SizedBox(height: 8),
                        Text(a['name']?.toString() ?? '',
                            style: const TextStyle(fontSize: 13, letterSpacing: 1)),
                        const SizedBox(height: 3),
                        Text(a['last_msg']?.toString() ?? '…',
                            maxLines: 2, overflow: TextOverflow.ellipsis,
                            style: const TextStyle(
                                fontSize: 11, color: Color(0xFF8B96AB), height: 1.4)),
                        const Spacer(),
                        ClipRRect(
                          borderRadius: BorderRadius.circular(2),
                          child: Container(height: 3, color: Colors.white12,
                            child: FractionallySizedBox(
                              alignment: Alignment.centerLeft,
                              widthFactor: aff.clamp(0.0, 1.0),
                              child: Container(
                                decoration: BoxDecoration(
                                  gradient: LinearGradient(colors: [ac, themes[themeIndex.value].ac2]))),
                          ))),
                        const SizedBox(height: 4),
                        Text('好感 ${(aff * 100).round()}% · ${a['turns']}轮 · 记忆${a['memories']}',
                            style: TextStyle(fontSize: 10, letterSpacing: 1, color: ac)),
                      ]),
                  );
                },
              ),
            ),
          _secT('足 迹'),
          Row(children: [
            for (final e in [
              [totals['turns'] ?? 0, '累计轮数'],
              [totals['conversations'] ?? 0, '同路人'],
              [totals['style_version'] ?? 0, '风格卡版本'],
              [mems.length, '共同经历'],
            ])
              Expanded(child: Container(
                margin: const EdgeInsets.symmetric(horizontal: 5),
                padding: const EdgeInsets.symmetric(vertical: 14),
                decoration: BoxDecoration(
                  color: Colors.white.withOpacity(.04),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: Colors.white.withOpacity(.09))),
                child: Column(children: [
                  Text('${e[0]}', style: TextStyle(
                      fontSize: 24, fontFamily: 'serif', color: ac)),
                  const SizedBox(height: 4),
                  Text('${e[1]}', style: const TextStyle(
                      fontSize: 10, letterSpacing: 3, color: Color(0xFF8B96AB))),
                ]),
              ))]),
          _secT('开 启 新 旅 程'),
          if (fresh.isEmpty)
            const Text('官方角色都已结伴。更多角色在下一版本解锁。',
                style: TextStyle(fontSize: 12,
                    fontStyle: FontStyle.italic, color: Color(0xFF6D7890)))
          else
            ...fresh.map((f0) {
              final f = Map<String, dynamic>.from(f0 as Map);
              final set = (f['avatar_set'] as Map?) ?? {};
              final img = (set['city'] ?? (set.isNotEmpty
                  ? set.values.first : f['avatar_url']))?.toString() ?? '';
              return Container(
                margin: const EdgeInsets.only(bottom: 12),
                height: 300,
                clipBehavior: Clip.antiAlias,
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(color: Colors.white.withOpacity(.12))),
                child: Stack(fit: StackFit.expand, children: [
                  img.isEmpty
                      ? Container(color: Colors.white10)
                      : Image.network(Api.hero(img), fit: BoxFit.cover,
                          alignment: Alignment.topCenter,
                          errorBuilder: (_, __, ___) => Container(color: Colors.white10)),
                  Container(
                    decoration: const BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topCenter, end: Alignment.bottomCenter,
                        stops: [.38, .88],
                        colors: [Colors.transparent, Color(0xF0070B14)])),
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.end,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(f['name']?.toString() ?? '',
                            style: const TextStyle(
                                fontSize: 20, letterSpacing: 3)),
                        const SizedBox(height: 5),
                        Text(f['tagline']?.toString() ?? '',
                            style: const TextStyle(
                                fontSize: 11, color: Color(0xFF9AA6BB))),
                        const SizedBox(height: 10),
                        Container(
                          padding: const EdgeInsets.symmetric(
                              horizontal: 18, vertical: 7),
                          decoration: BoxDecoration(
                            border: Border.all(color: ac),
                            borderRadius: BorderRadius.circular(2)),
                          child: Text('结 伴 同 行',
                              style: TextStyle(
                                  fontSize: 12, letterSpacing: 4, color: ac)),
                        ),
                      ]),
                  ),
                  Positioned.fill(
                    child: Material(color: Colors.transparent,
                      child: InkWell(onTap: () => tabIndex.value = 1)),
                  ),
                ]),
              );
            }),
          _secT('共 同 经 历'),
          if (mems.isEmpty)
            const Text('一起翻过第一座山之后，这里会开始写下「我们……」。',
                style: TextStyle(fontSize: 12,
                    fontStyle: FontStyle.italic, color: Color(0xFF6D7890)))
          else
            ...mems.map((m) => Container(
              margin: const EdgeInsets.symmetric(vertical: 5),
              padding: const EdgeInsets.symmetric(horizontal: 15, vertical: 11),
              decoration: BoxDecoration(
                color: Colors.white.withOpacity(.04),
                borderRadius: const BorderRadius.only(
                  topLeft: Radius.circular(3), bottomLeft: Radius.circular(3),
                  topRight: Radius.circular(8), bottomRight: Radius.circular(8)),
                border: Border(left: BorderSide(color: ac, width: 2))),
              child: Text(m.toString(),
                  style: TextStyle(
                      fontSize: 13, height: 1.7, fontStyle: FontStyle.italic,
                      color: Colors.white.withOpacity(.82))),
            )),
        ],
      ),
    );
  }
}
