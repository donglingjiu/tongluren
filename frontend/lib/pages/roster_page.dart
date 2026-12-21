// ═══ 同路人 · pages/roster_page.dart —— 相遇选人（v0.7 组O续）═══
import 'package:flutter/material.dart';
import '../api.dart';
import '../theme.dart';

class RosterPage extends StatefulWidget { const RosterPage({super.key});
  @override State<RosterPage> createState() => _RosterPageState(); }

class _RosterPageState extends State<RosterPage> {
  List<dynamic> _chars = [];
  bool _loading = false, _joining = false;
  String? _err;
  int _idx = 0;
  final _pc = PageController(viewportFraction: .86);

  @override void initState() { super.initState(); _load(); }
  @override void dispose() { _pc.dispose(); super.dispose(); }

  Future<void> _load() async {
    if (!Api.isAuthed) { try { await Api.init(); } catch (_) {} }
    setState(() { _loading = true; _err = null; });
    try {
      final list = await Api.characters();
      setState(() { _chars = list; _loading = false; });
      if (_chars.isNotEmpty) themeIndex.value = _idx % 3;
    } catch (e) { setState(() { _err = '$e'; _loading = false; }); }
  }

  Future<void> _join(Map c) async {
    if (_joining) return;
    setState(() => _joining = true);
    try {
      Api.heroSet = (c['avatar_set'] as Map?)?.cast<String, dynamic>(); await Api.create((c['id'] as num).toInt());
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
          content: Text('旅程开始——与「${c['name']}」同行', style: const TextStyle(color: Colors.white)),
          backgroundColor: themes[themeIndex.value].ac.withOpacity(.9),
          behavior: SnackBarBehavior.floating));
        tabIndex.value = 2;
      }
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text('结伴失败：$e')));
    } finally { if (mounted) setState(() => _joining = false); }
  }

  @override Widget build(BuildContext context) {
    final ac = themes[themeIndex.value].ac;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Padding(padding: const EdgeInsets.fromLTRB(20, 14, 20, 0),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('相 遇', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: Colors.white.withOpacity(.92))),
          const SizedBox(height: 4),
          Text('每一次相遇，都是一段未知的旅程', style: TextStyle(fontSize: 12, color: Colors.white.withOpacity(.45))),
        ])),
      Expanded(child: _loading
        ? const Center(child: CircularProgressIndicator(strokeWidth: 2))
        : _err != null
          ? Center(child: Column(mainAxisSize: MainAxisSize.min, children: [
              Text('$_err', textAlign: TextAlign.center, style: TextStyle(color: Colors.white.withOpacity(.6), fontSize: 13)),
              const SizedBox(height: 12),
              OutlinedButton(onPressed: _load, child: Text('重试', style: TextStyle(color: ac)))]))
          : PageView.builder(
              controller: _pc,
              itemCount: _chars.length,
              onPageChanged: (i) { setState(() => _idx = i); themeIndex.value = i % 3; },
              itemBuilder: (context, i) => _card(_chars[i] as Map, ac))),
      Padding(padding: const EdgeInsets.only(bottom: 14, top: 10),
        child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          for (var i = 0; i < _chars.length; i++)
            Container(width: i == _idx ? 18 : 6, height: 6, margin: const EdgeInsets.symmetric(horizontal: 3),
              decoration: BoxDecoration(color: i == _idx ? ac : Colors.white.withOpacity(.25), borderRadius: BorderRadius.circular(3)))])),
    ]);
  }

  Widget _card(Map c, Color ac) {
    final img = ((c['avatar_set'] as Map?)?['city'] ?? c['avatar_url'])?.toString() ?? '';
    return Padding(padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 4),
      child: ClipRRect(borderRadius: BorderRadius.circular(22),
        child: Stack(fit: StackFit.expand, children: [
          if (img.isNotEmpty)
            Image.network(Api.hero(img), fit: BoxFit.cover,
              errorBuilder: (_, __, ___) => Container(color: const Color(0xFF141B33),
                alignment: Alignment.center, child: const Icon(Icons.person, color: Colors.white24, size: 64)))
          else Container(color: const Color(0xFF141B33)),
          Container(decoration: BoxDecoration(gradient: LinearGradient(
            begin: Alignment.topCenter, end: Alignment.bottomCenter,
            stops: const [.45, 1], colors: [Colors.transparent, Colors.black.withOpacity(.85)]))),
          Positioned.fill(child: GestureDetector(onTap: () => _join(c), behavior: HitTestBehavior.translucent)),
          Padding(padding: const EdgeInsets.all(20),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisAlignment: MainAxisAlignment.end, children: [
              Text('${c['name'] ?? ''}', style: const TextStyle(fontSize: 30, fontWeight: FontWeight.w700, color: Colors.white)),
              const SizedBox(height: 4),
              Text('${c['tagline'] ?? ''}', style: TextStyle(fontSize: 13, color: Colors.white.withOpacity(.75))),
              const SizedBox(height: 8),
              Text('「${c['greeting'] ?? ''}」', maxLines: 2, overflow: TextOverflow.ellipsis,
                style: TextStyle(fontSize: 12, fontStyle: FontStyle.italic, color: Colors.white.withOpacity(.5), height: 1.5)),
              const SizedBox(height: 16),
              SizedBox(width: double.infinity, height: 44,
                child: OutlinedButton(
                  onPressed: _joining ? null : () => _join(c),
                  style: OutlinedButton.styleFrom(
                    side: BorderSide(color: ac.withOpacity(.9), width: 1.4),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(22))),
                  child: _joining
                    ? SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2, color: ac))
                    : const Text('结 伴 同 行', style: TextStyle(letterSpacing: 6, fontSize: 14, color: Colors.white)))),
            ])),
        ])));
  }
}
