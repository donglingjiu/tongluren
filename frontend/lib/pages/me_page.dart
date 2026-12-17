// ═══ 同路人 · pages/me_page.dart —— 我的（v0.7 组O续：合规红线 UI 补齐）═══
import 'package:flutter/material.dart';
import '../api.dart';
import '../theme.dart';

class MePage extends StatefulWidget { const MePage({super.key});
  @override State<MePage> createState() => _MePageState(); }

class _MePageState extends State<MePage> {
  int? _left;
  bool _sync = true, _busy = false;
  String? _err;

  @override void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    if (!Api.isAuthed) { try { await Api.init(); } catch (_) {} }
    setState(() { _sync = Api.styleSyncOn; _err = null; });
    try {
      final q = await Api.quota();
      setState(() => _left = (q['quota_left'] as num?)?.toInt());
    } catch (e) { setState(() => _err = '$e'); }
  }

  Future<void> _toggle(bool v) async {
    setState(() { _sync = v; _busy = true; });
    try {
      await Api.styleToggle(v);
    } catch (e) {
      setState(() => _sync = !v);
      if (mounted) ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text('切换失败：$e')));
    } finally { if (mounted) setState(() => _busy = false); }
  }

  @override Widget build(BuildContext context) {
    final ac = themes[themeIndex.value].ac;
    return ListView(padding: const EdgeInsets.fromLTRB(20, 14, 20, 24), children: [
      Text('我 的', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: Colors.white.withOpacity(.92))),
      const SizedBox(height: 18),
      Container(padding: const EdgeInsets.symmetric(vertical: 26),
        decoration: BoxDecoration(color: Colors.white.withOpacity(.05),
          borderRadius: BorderRadius.circular(20), border: Border.all(color: Colors.white.withOpacity(.08))),
        child: Column(children: [
          Row(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.baseline,
            textBaseline: TextBaseline.alphabetic, children: [
              Text('${_left ?? '--'}', style: TextStyle(fontSize: 52, fontWeight: FontWeight.w700, color: ac)),
              Text(' / 10 轮', style: TextStyle(fontSize: 15, color: Colors.white.withOpacity(.5)))]),
          const SizedBox(height: 6),
          Text('今日免费对话额度', style: TextStyle(fontSize: 12, letterSpacing: 3, color: Colors.white.withOpacity(.45))),
          const SizedBox(height: 4),
          Text('免费额度是成本红线 · 明日自动恢复', style: TextStyle(fontSize: 11, color: Colors.white.withOpacity(.3)))])),
      const SizedBox(height: 16),
      Container(decoration: BoxDecoration(color: Colors.white.withOpacity(.05),
          borderRadius: BorderRadius.circular(20), border: Border.all(color: Colors.white.withOpacity(.08))),
        child: Column(children: [
          Material(color: Colors.transparent, child: SwitchListTile(value: _sync, onChanged: _busy ? null : _toggle, activeColor: ac,
            title: const Text('语言风格同化', style: TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.w600)),
            subtitle: Text('三阶段：观察 → 模仿 → 融合', style: TextStyle(color: Colors.white.withOpacity(.45), fontSize: 12)))),
          Divider(height: 1, color: Colors.white.withOpacity(.08)),
          Padding(padding: const EdgeInsets.all(16),
            child: Text('🔒 合规说明：开启后，AI 仅在与你的对话中学习并注入你的用词习惯，全过程透明可见。'
                '\n随时关闭 = 立即停止学习与注入；你的语言数据不会被用于任何其他用户。',
              style: TextStyle(fontSize: 12, height: 1.7, color: Colors.white.withOpacity(.5))))])),
      const SizedBox(height: 16),
      if (_err != null) Text('⚠ $_err', style: TextStyle(color: Colors.redAccent.withOpacity(.8), fontSize: 12)),
      const SizedBox(height: 8),
      Center(child: Text('同路人 · Flutter Web v0.7', style: TextStyle(fontSize: 11, color: Colors.white.withOpacity(.28)))),
    ]);
  }
}
