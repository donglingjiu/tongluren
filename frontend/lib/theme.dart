// ═══ 同路人 · 三主题（实测校准：--ac/--ac2 来自 index.html 真值；bg 三主题统一）═══
// 0=城市蓝 苏晚晴 | 1=篝火橙 老周 | 2=山野绿 林小满
import 'package:flutter/material.dart';

final ValueNotifier<int> themeIndex = ValueNotifier<int>(0);

class AppTheme {
  final String label;
  final Color ac;   // 主强调（原 --ac）
  final Color ac2;  // 副强调/渐变终点（原 --ac2）
  final Color bg;   // 夜空底（原 body background #070b14，三主题统一）
  const AppTheme(this.label, this.ac, this.ac2, this.bg);
}

const List<AppTheme> themes = [
  AppTheme('苏晚晴', Color(0xFF6FB7FF), Color(0xFFA8D4FF), Color(0xFF070B14)),
  AppTheme('老周',   Color(0xFFF0A35E), Color(0xFFFFC98F), Color(0xFF070B14)),
  AppTheme('林小满', Color(0xFF9FF5CF), Color(0xFFC8FFE8), Color(0xFF070B14)),
];

/// 全局页签索引（组O续：供页面跨页跳转，相遇→对话）
final tabIndex = ValueNotifier<int>(0);
