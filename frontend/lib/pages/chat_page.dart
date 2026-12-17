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
  String? _err;
  Map<String, dynamic>? _meta;

  @override void initState() {
    super.initState();
    _dotTimer = Timer.periodic(const Duration(milliseconds: 450), (_) {
      if (_typing && mounted) setState(() => _dots = (_dots + 1) % 3);
    });
    _load();
  }
  @override void dispose() { _dotTimer?.cancel(); _ctrl.dispose(); _scroll.dispose(); super.dispose(); }

  Future<void> _load() async {
    if (!Api.isAuthed) { try { await Api.init(); } catch (_) {} }
    setState(() { _loading = true; _err = null; });
    try {
      if (Api.curCid == null) { setState(() { _msgs = []; _loading = false; }); return; }
      final list = await Api.messages() as List;
      setState(() {
        _msgs = list.map((m) => Msg('${m['role']}', '${m['text'] ?? ''}')).toList();
        _loading = false;
      });
      _scrollBottom();
    } catch (e) { setState(() { _err = '$e'; _loading = false; }); }
  }

  void _scrollBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scroll.hasClients) _scroll.jumpTo(_scroll.position.maxScrollExtent);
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
      if (scene.trim().isNotEmpty) more.add(Msg('scene', scene));
      more.add(Msg('ai', '${r['reply'] ?? ''}'));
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

  bool _isAside(String t) { final s = t.trim(); return s.startsWith('（') || s.startsWith('('); }

  Widget _bubble(Msg m) {
    if (m.role == 'scene' || (m.role == 'ai' && _isAside(m.text))) {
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

  @override Widget build(BuildContext context) {
    final ac = themes[themeIndex.value].ac;
    return Column(children: [
      Padding(padding: const EdgeInsets.fromLTRB(20, 12, 20, 6),
        child: Row(children: [
          Text('对 话', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: Colors.white.withOpacity(.92))),
          const Spacer(),
          if (_meta != null) ...[
            _chip('第 ${_meta!['turns'] ?? 0} 轮', ac), const SizedBox(width: 6),
            _chip('好感 ${_meta!['affinity'] ?? 0}', ac), const SizedBox(width: 6),
            _chip('风格 ${_meta!['style_fusion'] ?? 0}%', ac)],
        ])),
      Expanded(child: _loading
        ? const Center(child: CircularProgressIndicator(strokeWidth: 2))
        : (_msgs.isEmpty && Api.curCid == null)
          ? Center(child: Text('还没有进行中的对话\n去「相遇」挑一位同路人吧', textAlign: TextAlign.center,
              style: TextStyle(color: Colors.white.withOpacity(.5), height: 1.8)))
          : ListView.builder(
              controller: _scroll, padding: const EdgeInsets.symmetric(vertical: 12),
              itemCount: _msgs.length + (_typing ? 1 : 0),
              itemBuilder: (_, i) => i < _msgs.length ? _bubble(_msgs[i]) : _typingRow())),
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

  Widget _typingRow() => Padding(padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 8),
    child: Align(alignment: Alignment.centerLeft,
      child: Text('同路人正在输入${'·' * (_dots + 1)}',
        style: TextStyle(fontStyle: FontStyle.italic, color: Colors.white.withOpacity(.4), fontSize: 13))));
}
