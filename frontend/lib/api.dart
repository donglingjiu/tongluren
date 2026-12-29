// ═══ 同路人 · api.dart v0.7 —— 契约层（组O全量：端点封装 + QuotaExceeded + 立绘URL）═══
import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

/// 免费额度用尽（HTTP 429）——UI 层弹窗拦截（宪法成本红线）
class QuotaExceeded implements Exception {
  final String detail;
  QuotaExceeded(this.detail);
  @override String toString() => detail;
}

class Api {
  static const String base = 'http://127.0.0.1:8000/api';
  static const String origin = 'http://127.0.0.1:8000';
  static String? _token, _cid;
  static String? _greeting;
  /// 结伴成功全局通知（ChatPage 监听自动刷新）
  static final cidNotifier = ValueNotifier<String?>(null);
  static bool? _styleSyncOn;
  static bool? isPro; static Map<String, dynamic>? heroSet;

  static bool get isAuthed => _token != null;
  static String? get curCid => _cid;
  static String? get charGreeting => _greeting;
  static bool get styleSyncOn => _styleSyncOn ?? true;

  /// 立绘 URL（/heroes/x.png → 绝对地址）
  static String hero(String p) => p.startsWith('http') ? p : origin + p;

  // ── 启动即登录（device_id 免注册，对标原版 init()）──
  static Future<void> init() async {
    final prefs = await SharedPreferences.getInstance();
    var did = prefs.getString('device_id');
    if (did == null) {
      did = 'd-' + DateTime.now().millisecondsSinceEpoch.toRadixString(36);
      await prefs.setString('device_id', did);
    }
    final r = await _req('POST', '/auth/login', {'device_id': did}) as Map;
    _token = r['token'] as String?;
    _styleSyncOn = r['style_sync_on'] as bool?;
    isPro = r['is_pro'] as bool?;
    if (_token != null) await prefs.setString('token', _token!);
  }

  /// 离线兜底：恢复上次 token（失败静默）
  static Future<void> restoreToken() async {
    if (_token != null) return;
    final prefs = await SharedPreferences.getInstance();
    final t = prefs.getString('token');
    if (t != null && t.isNotEmpty) _token = t;
  }

  // ── HTTP 核心：Request → send → Response.fromStream（浏览器三步）──
  static Future<dynamic> _req(String method, String path, [Map<String, dynamic>? body]) async {
    final req = http.Request(method, Uri.parse(base + path));
    req.headers['Content-Type'] = 'application/json';
    if (_token != null) req.headers['Authorization'] = 'Bearer $_token';
    if (body != null) req.body = jsonEncode(body);
    final res = await http.Response.fromStream(await req.send());
    if (res.statusCode == 429) {
      var d = '今日免费额度已用完';
      try { d = (jsonDecode(res.body) as Map)['detail']?.toString() ?? d; } catch (_) {}
      throw QuotaExceeded(d);
    }
    if (res.statusCode >= 400) {
      var d = '请求失败（${res.statusCode}）';
      try { d = (jsonDecode(res.body) as Map)['detail']?.toString() ?? d; } catch (_) {}
      throw Exception(d);
    }
    return res.body.isEmpty ? <String, dynamic>{} : jsonDecode(res.body);
  }

  // ── 只读端点 ──
  static Future<Map<String, dynamic>> home() async =>
      Map<String, dynamic>.from(await _req('GET', '/home') as Map);
  static Future<Map<String, dynamic>> quota() async =>
      Map<String, dynamic>.from(await _req('GET', '/quota/me') as Map);
  static Future<List<dynamic>> characters() async =>
      (await _req('GET', '/characters')) as List;

  // ── 对话 ──
  static Future<String> create(int characterId) async {
    final r = await _req('POST', '/conversations', {'character_id': characterId}) as Map;
    final cid = r['id'] ?? r['conversation_id'];
    _cid = cid?.toString();
    _greeting = r['greeting']?.toString();
    cidNotifier.value = _cid;
    return _cid!;
  }

  static Future<List<dynamic>> messages() async =>
      _cid == null ? <dynamic>[] : (await _req('GET', '/conversations/$_cid/messages')) as List;

  static Future<Map<String, dynamic>> send(String text, {int? chapter}) async {
    if (_cid == null) throw Exception('尚未结伴同行——先去「相遇」选人');
    return Map<String, dynamic>.from(
        await _req('POST', '/conversations/$_cid/messages', {'content': text, if (chapter != null) 'chapter': chapter}) as Map);
  }

  // ── 风格同化开关（合规红线：透明可关）──
  static Future<void> styleToggle(bool on) async {
    await _req('POST', '/style/toggle', {'on': on});
    _styleSyncOn = on;
  }
}
