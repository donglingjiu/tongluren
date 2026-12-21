// ═══ 同路人 · pages/chat_page.dart —— 对话流（v0.7 组O续）═══
import 'dart:async';
import 'package:flutter/material.dart';
import '../api.dart';
import '../theme.dart';

class Msg { final String role; final String text; Msg(this.role, this.text); }

class ChatPage extends StatefulWidget { const ChatPage({super.key});
  @override State<ChatPage> createState() => _ChatPageState(); }

class _ChatPageState extends State<ChatPage> {
  final _ctrl = TextEditingController();
  final _scroll = ScrollController();
  Timer? _dotTimer;
  int _dots = 0;
  List<Msg> _msgs = [];
  bool _loading = false, _typing = false;
  String? _err; String _scene = "city"; List<dynamic> _choices = const []; bool _intro = true; static const Map<String, String> _introMap = {"city": "清晨的街口，雾还没散。你和她约在这里——故事从这里开始。", "mountain": "山风扑面，台阶向上没进云里。她走在前面半步，回头喊你跟上。", "campfire": "篝火噼啪，火星升进星空。她往火堆里添了根柴，让你坐近一点。", "casual": "下午的咖啡店，她把两杯里的其中一杯推到你面前。"};
  Map<String, dynamic>? _meta;

  @override void initState() {
    super.initState();
    _dotTimer = Timer.periodic(const Duration(milliseconds: 450), (_) {
      if (_typing && mounted) setState(() => _dots = (_dots + 1) % 3);
    });
    _load();
    Api.cidNotifier.addListener(_onCid); Future.delayed(const Duration(milliseconds: 2600), () { if (mounted) setState(() => _intro = false); });
  }
  void _onCid() => _load();

  @override void dispose() { _dotTimer?.cancel(); Api.cidNotifier.removeListener(_onCid); _ctrl.dispose(); _scroll.dispose(); super.dispose(); }

  Future<void> _load() async {
    if (!Api.isAuthed) { try { await Api.init(); } catch (_) {} }
    setState(() { _loading = true; _err = null; });
    try {
      if (Api.curCid == null) { setState(() { _msgs = []; _loading = false; }); return; }
      final list = await Api.messages() as List;
      setState(() {
        _msgs = list.map((m) => Msg('${m['role']}', '${m['text'] ?? m['content'] ?? ''}')).toList();
        if (_msgs.isEmpty && Api.charGreeting != null) {           _msgs = [Msg('ai', Api.charGreeting!)];         }
        _loading = false;
      });
      _scrollBottom();
    } catch (e) { setState(() { _err = '$e'; _loading = false; }); }
  }

  void _scrollBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scroll.hasClients) _scroll.jumpTo(0);
    });
  }

  Future<void> _sendMsg() async {
    final text = _ctrl.text.trim();
    if (text.isEmpty || _typing || Api.curCid == null) return;
    _ctrl.clear();
    setState(() { _msgs = [..._msgs, Msg('me', text)]; _typing = true; _err = null; });
    _scrollBottom();
    try {
      final r = await Api.send(text);
      final more = <Msg>[];
      final scene = '${r['scene'] ?? ''}';
      if (scene.trim().isNotEmpty) _scene = scene;
      _splitReply('${r['reply'] ?? ''}', more); _choices = (r['choices'] as List?) ?? const []; if (mounted) setState(() {}); Future.delayed(const Duration(milliseconds: 800), () { if (mounted) _showChoices(); });
      setState(() { _msgs = [..._msgs, ...more]; _meta = r; _typing = false; });
      _scrollBottom();
    } on QuotaExceeded catch (q) {
      setState(() => _typing = false);
      if (!mounted) return;
      showDialog(context: context, builder: (_) => AlertDialog(
        backgroundColor: const Color(0xFF1B2340),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: const Text('今日额度已用完', style: TextStyle(color: Colors.white)),
        content: Text('${q.detail}\n\n明天再来吧——同路人不会走远。',
          style: const TextStyle(color: Colors.white70, height: 1.6)),
        actions: [TextButton(onPressed: () => Navigator.pop(context),
          child: const Text('我知道了'))]));
    } catch (e) { setState(() { _typing = false; _err = '$e'; }); }
  }

  void _splitReply(String reply, List<Msg> out) { final re = RegExp("（[^）]*）|\\([^)]*\\)|【[^】]*】"); var pos = 0; for (final m in re.allMatches(reply)) { if (m.start > pos) { final seg = reply.substring(pos, m.start).trim(); if (seg.isNotEmpty) out.add(Msg("ai", seg)); } final g = m.group(0)!; if (g.startsWith("【")) out.add(Msg("act", g)); else out.add(Msg("scene", g)); pos = m.end; } if (pos < reply.length) { final seg = reply.substring(pos).trim(); if (seg.isNotEmpty) out.add(Msg("ai", seg)); } if (out.isEmpty) out.add(Msg("ai", reply)); } bool _isAside(String t) { final s = t.trim(); return s.startsWith('（') || s.startsWith('('); }

  Widget _bubble(Msg m) {
    if (m.role == "act" || m.role == "scene") { return Padding(padding: const EdgeInsets.symmetric(vertical: 4, horizontal: 16), child: Center(child: Text(m.text, textAlign: TextAlign.center, style: const TextStyle(fontStyle: FontStyle.italic, color: Colors.white54, fontSize: 12)))); } if (m.role == 'scene' || (m.role == 'ai' && _isAside(m.text))) {
      return Padding(padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 8),
        child: Text(m.text, textAlign: TextAlign.center,
          style: TextStyle(fontStyle: FontStyle.italic, fontSize: 13, height: 1.5,
            color: Colors.white.withOpacity(.55))));
    }
    final me = m.role == 'me';
    return Align(alignment: me ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(margin: const EdgeInsets.symmetric(vertical: 6, horizontal: 8),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * .72),
        decoration: BoxDecoration(
          color: me ? themes[themeIndex.value].ac.withOpacity(.85) : Colors.white.withOpacity(.08),
          borderRadius: BorderRadius.only(
            topLeft: const Radius.circular(16), topRight: const Radius.circular(16),
            bottomLeft: Radius.circular(me ? 16 : 4), bottomRight: Radius.circular(me ? 4 : 16))),
        child: Text(m.text, style: const TextStyle(color: Colors.white, fontSize: 15, height: 1.55))));
  }

  bool _spriteDim() { final n = _msgs.length; return n > 0 && _msgs[n - 1].role == 'me'; } @override Widget build(BuildContext context) {
    final ac = themes[themeIndex.value].ac; final heroUrl = "/heroes/su_city.png";
    return Column(children: [
      Padding(padding: const EdgeInsets.fromLTRB(20, 12, 20, 6),
        child: Row(children: [
          Text('对 话', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: Colors.white.withOpacity(.92))),
          const Spacer(),
          if (_meta != null) ...[
            _chip('章 ${(_meta!['turns'] ?? 0) ~/ 9 + 1}·集 ${(_meta!['turns'] ?? 0) ~/ 3 + 1}', ac), _chip('旅程 D${_meta!['turns'] ?? 0}', ac), const SizedBox(width: 6),
            _chip('羁绊 ${((_meta!['affinity'] ?? 0) * 100).round()}%', ac), const SizedBox(width: 6),
            ],
        ])),
      Expanded(child: _loading
        ? const Center(child: CircularProgressIndicator(strokeWidth: 2))
        : (_msgs.isEmpty && Api.curCid == null)
          ? Center(child: Text('还没有进行中的对话\n去「相遇」挑一位同路人吧', textAlign: TextAlign.center,
              style: TextStyle(color: Colors.white.withOpacity(.5), height: 1.8)))
: Stack(fit: StackFit.expand, children: [ if (heroUrl.isNotEmpty) Positioned.fill(child: Align(alignment: Alignment.bottomLeft, child: FractionallySizedBox(widthFactor: .58, heightFactor: .75, child: AnimatedOpacity(duration: const Duration(milliseconds: 400), opacity: _spriteDim() ? .35 : 1.0, child: Image.network(Api.hero(heroUrl), fit: BoxFit.cover, alignment: Alignment.topCenter, errorBuilder: (_, __, ___) => const SizedBox.shrink()))))), Positioned.fill(child: DecoratedBox(decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, stops: const [0, .5, 1], colors: [Colors.black.withOpacity(.35), Colors.transparent, const Color(0xB3070B14)])))), if (_intro) Positioned.fill(child: Container(color: const Color(0xE6070B14), child: Center(child: Text(_introMap[_scene] ?? _introMap["city"]!, textAlign: TextAlign.center, style: const TextStyle(color: Colors.white70, fontStyle: FontStyle.italic, fontSize: 15, height: 1.8))))), ListView.builder(
              controller: _scroll, reverse: true, padding: const EdgeInsets.symmetric(vertical: 12),
              itemCount: _msgs.length + (_typing ? 1 : 0),
              itemBuilder: (_, i) => _cinema(_msgs.length + (_typing ? 1 : 0) - 1 - i)),],)),
      if (_err != null) Padding(padding: const EdgeInsets.all(8),
        child: Text('⚠ $_err', style: TextStyle(color: Colors.redAccent.withOpacity(.8), fontSize: 12))),
      SafeArea(top: false,
        child: Container(padding: const EdgeInsets.fromLTRB(14, 8, 14, 10),
          decoration: BoxDecoration(color: Colors.black.withOpacity(.25)),
          child: Row(children: [
            Expanded(child: TextField(controller: _ctrl, style: const TextStyle(color: Colors.white, fontSize: 15),
              onSubmitted: (_) => _sendMsg(),
              decoration: InputDecoration(
                hintText: Api.curCid == null ? '先去「相遇」结伴一位同路人' : '说点什么……',
                hintStyle: TextStyle(color: Colors.white.withOpacity(.35)),
                filled: true, fillColor: Colors.white.withOpacity(.06),
                contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(24), borderSide: BorderSide.none)))),
            const SizedBox(width: 8),
            GestureDetector(onTap: _sendMsg,
              child: Container(width: 44, height: 44,
                decoration: BoxDecoration(color: ac.withOpacity(.9), shape: BoxShape.circle),
                child: const Icon(Icons.arrow_upward_rounded, color: Colors.white)))]))),
    ]);
  }

  Widget _chip(String t, Color c) => Container(padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
    decoration: BoxDecoration(border: Border.all(color: c.withOpacity(.5)), borderRadius: BorderRadius.circular(20)),
    child: Text(t, style: TextStyle(color: Colors.white.withOpacity(.75), fontSize: 11)));

  Widget _cinema(int i) { final n = _msgs.length; if (i >= n) return _typingRow(); if (i < n - 4) return const SizedBox.shrink(); final m = _msgs[i]; if (m.role == 'act' || m.role == 'scene') { return Padding(padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 30), child: Center(child: Text(m.text, textAlign: TextAlign.center, style: const TextStyle(fontStyle: FontStyle.italic, color: Colors.white60, fontSize: 13.5, height: 1.6, shadows: [Shadow(blurRadius: 8, color: Colors.black87)])))); } if (m.role == 'me') { return _vnBox('你', m.text, mine: true); } return _vnBox('苏晚晴', m.text); } Widget _vnBox(String name, String text, {bool mine = false}) { return Padding(padding: const EdgeInsets.fromLTRB(20, 12, 20, 8), child: Container(width: double.infinity, padding: const EdgeInsets.fromLTRB(18, 14, 18, 16), decoration: BoxDecoration(color: mine ? Colors.black.withValues(alpha: .38) : Colors.black.withValues(alpha: .58), borderRadius: BorderRadius.circular(14), border: Border.all(color: mine ? Colors.white24 : const Color(0xFFFF8FA3).withValues(alpha: .6), width: 1.2)), child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [Text(name, style: TextStyle(color: mine ? Colors.white54 : const Color(0xFFFFB3C0), fontSize: 13, fontWeight: FontWeight.w600, letterSpacing: 2)), const SizedBox(height: 6), Text(text, style: const TextStyle(color: Colors.white, fontSize: 15.5, height: 1.75))]))); } void _showChoices() { if (_choices.isEmpty) return; showDialog(context: context, barrierDismissible: false, barrierColor: Colors.black.withValues(alpha: .55), builder: (_) => AlertDialog(backgroundColor: const Color(0xFF0B1420), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14), side: const BorderSide(color: Colors.white24)), title: const Text('你的选择', textAlign: TextAlign.center, style: TextStyle(color: Colors.white70, fontSize: 14, letterSpacing: 4)), content: Column(mainAxisSize: MainAxisSize.min, children: [for (final c in _choices) Padding(padding: const EdgeInsets.symmetric(vertical: 6), child: SizedBox(width: 240, child: ElevatedButton(style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF12283B), foregroundColor: Colors.white, padding: const EdgeInsets.symmetric(vertical: 13)), onPressed: () { Navigator.pop(context); setState(() { _choices = const []; }); _ctrl.text = c.toString(); _sendMsg(); }, child: Text(c.toString(), textAlign: TextAlign.center, style: const TextStyle(fontSize: 14, height: 1.4)))))]))); } Widget _typingRow() => Padding(padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 8),
    child: Align(alignment: Alignment.centerLeft,
      child: Text('同路人正在输入${'·' * (_dots + 1)}',
        style: TextStyle(fontStyle: FontStyle.italic, color: Colors.white.withOpacity(.4), fontSize: 13))));
}
