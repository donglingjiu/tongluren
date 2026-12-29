import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
// P3: LLM失败兜底话术池
import 'package:http/http.dart' as http;
import '../design_system/tokens.dart';
import '../design_system/widgets.dart';
import '../fx/sky.dart';
import '../fx/particles.dart';
import '../theme.dart';
const List<String> kFallbackLines = [
  '（信号断续，她的声音隔着风传得很远）山里信号不好，刚才没听清——你再说一遍？',
  '（她发出半条消息又撤回，片刻后补上）……风太大了，信号被吹跑了。',
  '（隔了一会儿，页面才刷新出来）山里没信号，刚才掉线了。你刚说到哪了？',
];


/// 互动阅读页 v2：真引擎三步链（login→conversation→messages）+ mode 分支渲染 + affinity 实时跳动
class ReadPage extends StatefulWidget {
  const ReadPage({super.key});
  @override
  State<ReadPage> createState() => _ReadPageState();
}

class _ReadPageState extends State<ReadPage> {
  List<Map<String, dynamic>> _items = [];
  List<String> _choices = [];
  double _affinity = 0.0;
  int _turns = 0;
  int _fbIdx = -1;
  String _fbNext() {
    _fbIdx = (_fbIdx + 1) % kFallbackLines.length;
    return kFallbackLines[_fbIdx];
  }
  int? _quota;
 String _bgScene = 'city';
 static const Map<String, String> _bgMap = {'city': 'assets/bg/city.jpg', 'mountain': 'assets/bg/mountain.jpg', 'campfire': 'assets/bg/camp.jpg', 'camp': 'assets/bg/camp.jpg', 'night': 'assets/bg/night.jpg'};
  bool _loading = true;
  bool _sending = false;
  int _chapter = 1;
  String _chapterTitle = '出发前夜';
  String? _token;
  String? _convId;
  final TextEditingController _input = TextEditingController();
  final ScrollController _scroll = ScrollController();
  static const _base = 'http://127.0.0.1:8000';

  Map<String, dynamic> _dec(http.Response r) => json.decode(utf8.decode(r.bodyBytes)) as Map<String, dynamic>;

  String _pick(Map<String, dynamic> d, List<String> keys, [String def = '']) {
    for (final k in keys) {
      final v = d[k];
      if (v != null && v.toString().trim().isNotEmpty) return v.toString();
    }
    return def;
  }

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final arg = ModalRoute.of(context)?.settings.arguments;
      if (arg is int) {
        _chapter = arg;
      } else if (arg is Map) {
        _chapter = (arg['id'] as num?)?.toInt() ?? 1;
        final s0 = arg['scene']?.toString() ?? '';
        if (s0.isNotEmpty) _bgScene = s0;
      }
      _load();
    });
  }

  Future<void> _load() async {
    List<Map<String, dynamic>> items = [];
    String epScene = ''; // P3-1c 章级scene（try内赋值，setState外用）
    try {
      final r = await http.get(Uri.parse('$_base/api/script/ep/$_chapter')).timeout(const Duration(seconds: 6));
      final d = _dec(r);
      _chapterTitle = _pick(d, ['title'], _chapterTitle);
    epScene = (_pick(d, ['scene'], '') ?? '').toString(); // P3-1c
      final raw = (d['lines'] ?? []) as List;
      items = raw.map((e) => Map<String, dynamic>.from(e as Map)).toList();
    // P3-4: 预写行【】导演提示拆出独立条目（与 LLM 响应路径同规则）
    final List<Map<String, dynamic>> _split = [];
    for (final e in items) {
      final txt = (e['text'] ?? '').toString();
      final _acts = RegExp('【[^】]*】').allMatches(txt).map((m) => m.group(0)!).toList();
      final _body = _acts.isEmpty ? txt : txt.replaceAll(RegExp('【[^】]*】'), '').trim();
      for (final a in _acts) {
        _split.add({'type': 'act', 'text': a});
      }
      if (_body.isNotEmpty) {
        final _ne = Map<String, dynamic>.from(e);
        _ne['text'] = _body;
        _split.add(_ne);
      }
    }
    items = _split;
      final lastChoices = raw.whereType<Map>().lastWhere((e) => (e['choices'] as List?)?.isNotEmpty == true, orElse: () => {});
      _choices = ((lastChoices['choices'] as List?) ?? []).map((e) => e is Map ? (e['text'] ?? '').toString() : e.toString()).where((s) => s.isNotEmpty).toList();
    } catch (_) {
      items = [
        {'type': 'narration', 'text': '夜雨将至。城市在窗外亮起，背包摊开在地板上，登山杖斜倚着桌角。'},
        {'type': 'line', 'role': '苏晚晴', 'text': '三个半小时车程，天亮前能到山脚。你确定要跟？', 'direction': '她回头看你，眼神在确认，也在试探'},
      ];
    }
    if (!mounted) return;
    setState(() { _items = items; _loading = false; if (epScene.isNotEmpty) _bgScene = epScene; // P3-1c 章级scene
        for (final e in items.reversed) { final s = (e['scene'] ?? '').toString(); if (s.isNotEmpty) { _bgScene = s; break; } } });
    _jumpBottom();
    _ensureSession();
  }

  Future<void> _ensureSession() async {
    try {
      if (_token == null) {
        final r = await http.post(Uri.parse('$_base/api/auth/login'),
            headers: const {'Content-Type': 'application/json'},
            body: json.encode({'device_id': 'flutter-web-001'})).timeout(const Duration(seconds: 6));
        _token = _dec(r)['token']?.toString();
      }
      if (_convId == null && _token != null) {
        final r2 = await http.post(Uri.parse('$_base/api/conversations'),
            headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer $_token'},
            body: json.encode({'character_id': 1})).timeout(const Duration(seconds: 6));
        final d2 = _dec(r2);
        _convId = d2['id']?.toString();
        final g = d2['greeting']?.toString() ?? '';
        if (g.isNotEmpty && mounted) {
          setState(() { _items.insert(0, {'type': 'line', 'role': '苏晚晴', 'text': g, 'direction': ''}); });
          _jumpBottom();
        }
      }
    } catch (_) {}
  }

  void _jumpBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scroll.hasClients) {
        _scroll.animateTo(_scroll.position.maxScrollExtent, duration: const Duration(milliseconds: 350), curve: Curves.easeOut);
      }
    });
  }

  Future<void> _send(String text) async {
    if (text.trim().isEmpty || _sending) return;
    setState(() { _sending = true; _items.add({'type': 'user', 'text': text.trim()}); });
    _jumpBottom();
    await _ensureSession();
    if (_convId == null) {
      if (mounted) setState(() { _items.add({'type': 'line', 'role': '苏晚晴', 'text': '（信号不好，稍后再试）', 'direction': ''}); _sending = false; });
      _jumpBottom();
      return;
    }
    try {
      final r = await http.post(Uri.parse('$_base/api/conversations/$_convId/messages'),
          headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer $_token'},
          body: json.encode({'content': text.trim(), 'chapter': _chapter})).timeout(const Duration(seconds: 60));
      final d = _dec(r);
      final mode = d['mode']?.toString() ?? 'narration';
      final reply = _pick(d, ['reply'], _fbNext());
      if (mode == 'narration') {
        _items.add({'type': 'narration', 'text': reply});
      } else {
        _items.add({'type': 'line', 'role': '苏晚晴', 'text': reply, 'direction': _pick(d, ['direction'])});
      }
      final aff = d['affinity']; final ct = d['chapter_title']; if (ct is String && ct.isNotEmpty) _chapterTitle = ct; final ci = d['chapter_idx']; if (ci is num) _chapter = ci.toInt();
      if (aff is num) { final _prev = _affinity; _affinity = aff.toDouble().clamp(0.0, 1.0); if ((_affinity - _prev).abs() >= 0.01 && mounted) { ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('好感 ${_affinity > _prev ? '+' : ''}${((_affinity - _prev) * 100).round() / 100}'), duration: const Duration(seconds: 1))); } }
      _turns = (d['turns'] is num) ? (d['turns'] as num).toInt() : _turns;
      final _q = d['quota_left']; if (_q is num && _q >= 0) _quota = _q.toInt();
    final _s = d['scene']; if (_s != null && _s.toString().isNotEmpty) _bgScene = _s.toString();
      final ch = (d['choices'] as List?) ?? [];
      _choices = ch.map((e) => e is Map ? (e['text'] ?? '').toString() : e.toString()).where((s) => s.isNotEmpty).toList();
      if (!mounted) return;
      setState(() { _sending = false; });
      _jumpBottom();
    } catch (_) {
      if (!mounted) return;
      setState(() { _items.add({'type': 'line', 'role': '苏晚晴', 'text': _fbNext(), 'direction': ''}); _sending = false; });
      _jumpBottom();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.night,
      body: Stack(children: [
        Positioned.fill(child: AnimatedSwitcher(duration: const Duration(milliseconds: 600), child: Image.asset(_bgMap[_bgScene] ?? 'assets/bg/city.jpg', key: ValueKey(_bgScene), fit: BoxFit.cover))),
    const Positioned.fill(child: _FxOverlay()),
    Positioned.fill(child: DecoratedBox(decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [Colors.black.withOpacity(0.15), Colors.black.withOpacity(0.5)])))),
        Center(
          child: Container(
            margin: const EdgeInsets.symmetric(horizontal: 20, vertical: 32),
            constraints: const BoxConstraints(maxWidth: 680),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(12),
              gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors: [AppColors.parchmentA.withOpacity(0.88), AppColors.parchmentB.withOpacity(0.88)]),
              border: Border.all(color: AppColors.gold, width: 1.1),
              boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.45), blurRadius: 40, offset: const Offset(0, 10))],
            ),
            child: Column(children: [_top(), Expanded(child: _stream()), _composer()]),
          ),
        ),
      ]),
    );
  }

  Widget _top() => Container(
        padding: const EdgeInsets.fromLTRB(20, 14, 20, 10),
        child: Column(children: [
          Row(children: [
            IconButton(
                icon: const Icon(Icons.arrow_back, color: AppColors.goldDim, size: 20),
                onPressed: () => Navigator.of(context).pop(),
                padding: EdgeInsets.zero, constraints: const BoxConstraints()),
            const Spacer(),
            Text('第 $_chapter 章 · $_chapterTitle',
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600, color: AppColors.inkDeep, letterSpacing: 4)),
            const Spacer(),
            SizedBox(
              width: 110,
              child: Row(children: [
                const Text('好感', style: TextStyle(fontSize: 10, color: AppColors.goldDim)),
                const SizedBox(width: 6),
                Expanded(
                  child: Stack(children: [
                    Container(height: 3, decoration: BoxDecoration(color: AppColors.parchmentB, borderRadius: BorderRadius.circular(2))),
                    FractionallySizedBox(
                      widthFactor: _affinity.clamp(0.0, 1.0),
                      child: AnimatedContainer(
                          duration: const Duration(milliseconds: 400),
                          height: 3,
                          decoration: BoxDecoration(color: AppColors.gold, borderRadius: BorderRadius.circular(2))),
                    ),
                  ]),
                ),
                if (_quota != null)
                  Text(' ${_quota}', style: const TextStyle(fontSize: 10, color: AppColors.goldDim)),
              ]),
            ),
          ]),
          const SizedBox(height: 8),
          Row(children: [
            Expanded(child: Container(height: 0.8, color: AppColors.gold.withOpacity(0.5))),
            Container(width: 6, height: 6, margin: const EdgeInsets.symmetric(horizontal: 8), transform: Matrix4.identity()..rotateZ(0.785), decoration: BoxDecoration(border: Border.all(color: AppColors.gold))),
            Expanded(child: Container(height: 0.8, color: AppColors.gold.withOpacity(0.5))),
          ]),
        ]),
      );

  Widget _stream() {
    if (_loading) return const Center(child: CircularProgressIndicator(color: AppColors.goldDim));
    return ListView.builder(
      controller: _scroll,
      padding: const EdgeInsets.fromLTRB(26, 12, 26, 12),
      itemCount: _items.length + (_sending ? 1 : 0),
      itemBuilder: (context, i) {
        if (i >= _items.length) return _typing();
        return _item(_items[i]);
      },
    );
  }

  Widget _typing() => Padding(
        padding: const EdgeInsets.only(top: 8),
        child: Row(children: [
          _nameplate('苏晚晴'),
          const SizedBox(width: 10),
          const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2, color: AppColors.goldDim)),
    const SizedBox(width: 8),
    const Text('正在落笔', style: TextStyle(fontSize: 12, color: AppColors.goldDim, letterSpacing: 2)),
        ]),
      );

  Widget _nameplate(String role) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
        decoration: BoxDecoration(
          border: Border.all(color: AppColors.goldDim.withOpacity(0.8)),
          color: AppColors.parchmentA.withOpacity(0.6),
        ),
        child: Text(role, style: const TextStyle(fontSize: 11, color: AppColors.inkDeep, letterSpacing: 2)),
      );

  Widget _item(Map<String, dynamic> it) {
    final type = it['type']?.toString() ?? 'narration';
    if (type == 'user') {
      return Align(
        alignment: Alignment.centerRight,
        child: Container(
          margin: const EdgeInsets.symmetric(vertical: 8),
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 9),
          constraints: const BoxConstraints(maxWidth: 420),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(14),
            border: Border.all(color: AppColors.gold.withOpacity(0.7)),
            color: AppColors.parchmentA.withOpacity(0.85),
          ),
          child: Text(it['text']?.toString() ?? '', style: const TextStyle(fontSize: 14, height: 1.7, color: AppColors.inkDeep)),
        ),
      );
    }
    if (type == 'direction') {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: Text('（${it['text']}）', style: TextStyle(fontSize: 13, height: 1.7, color: AppColors.inkDeep.withOpacity(0.55), fontStyle: FontStyle.italic)),
      );
    }
    if (type == 'line') {
      final dir = it['direction']?.toString() ?? '';
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 10),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          _nameplate(it['role']?.toString() ?? '苏晚晴'),
          const SizedBox(height: 6),
          Text(it['text']?.toString() ?? '', style: const TextStyle(fontSize: 16, height: 1.8, color: AppColors.inkDeep)),
          if (dir.isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(top: 4),
              child: Text('（$dir）', style: TextStyle(fontSize: 12, color: AppColors.inkDeep.withOpacity(0.5), fontStyle: FontStyle.italic)),
            ),
        ]),
      );
    }
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Text('　　${it['text']?.toString() ?? ''}', style: const TextStyle(fontSize: 15, height: 1.9, color: AppColors.ink)),
    );
  }

  Widget _composer() {
    return Container(
      padding: const EdgeInsets.fromLTRB(20, 8, 20, 16),
      child: Column(mainAxisSize: MainAxisSize.min, children: [
    if (_choices.isNotEmpty)
      Column(children: [
        for (var i = 0; i < _choices.length; i++)
          Container(
            width: double.infinity,
            margin: const EdgeInsets.only(bottom: 10),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(8),
              border: Border.all(color: AppColors.gold.withOpacity(0.85), width: 1.1),
              color: AppColors.parchmentA.withOpacity(0.75),
            ),
            child: Material(
              color: Colors.transparent,
              child: InkWell(
                borderRadius: BorderRadius.circular(8),
                onTap: _sending ? null : () => _send(_choices[i]),
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 11),
                  child: Text(_choices[i],
                      style: const TextStyle(fontSize: 14, color: AppColors.inkDeep, height: 1.5)),
                ),
              ),
            ),
          ),
      ]),
        if (_choices.isNotEmpty) const SizedBox(height: 10),
        if (_choices.isEmpty)
        Row(children: [
          Expanded(
            child: TextField(
              controller: _input,
              enabled: !_sending,
              style: const TextStyle(fontSize: 14, color: AppColors.inkDeep),
              decoration: InputDecoration(
                hintText: _sending ? '苏晚晴正在回应……' : '对她说点什么……',
                hintStyle: const TextStyle(fontSize: 13, color: AppColors.goldDim),
                contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(20), borderSide: BorderSide(color: AppColors.goldDim.withOpacity(0.7))),
                enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(20), borderSide: BorderSide(color: AppColors.goldDim.withOpacity(0.7))),
                focusedBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(20), borderSide: const BorderSide(color: AppColors.gold, width: 1.4)),
              ),
              onSubmitted: _send,
            ),
          ),
          const SizedBox(width: 10),
          Material(
            color: AppColors.gold.withOpacity(0.18),
            borderRadius: BorderRadius.circular(20),
            child: InkWell(
              borderRadius: BorderRadius.circular(20),
              onTap: _sending ? null : () => _send(_input.text),
              child: const SizedBox(height: 42, width: 64, child: Center(child: Text('发 送', style: TextStyle(fontSize: 13, color: AppColors.gold, letterSpacing: 2)))),
            ),
          ),
        ]),
      ]),
    );
  }
}
/// 氛围叠加层：极光/流星/萤火（透明画，叠于场景图之上；SkyPainter 不透明故不叠）
class _FxOverlay extends StatefulWidget {
  const _FxOverlay();
  @override
  State<_FxOverlay> createState() => _FxOverlayState();
}

class _FxOverlayState extends State<_FxOverlay> {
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
      CustomPaint(
          painter: AuroraPainter(themes[themeIndex.value], _t),
          child: const SizedBox.expand()),
      CustomPaint(painter: MeteorPainter(_t), child: const SizedBox.expand()),
      const Positioned.fill(
          child: ParticleField(mode: PMode.firefly, count: 60, core: Color(0xFFFFD9A0), glow: Color(0xFFF0A35E))),
    ]);
  }
}
