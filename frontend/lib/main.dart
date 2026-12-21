// ═══ 同路人 · Flutter 基座入口（v0.6：启动即免注册登录接线）═══
import 'package:flutter/material.dart';
import 'api.dart';
import 'theme.dart';
import 'app.dart'; import 'pages/book_intro_page.dart'; import 'pages/book_toc_page.dart'; import 'pages/role_page.dart'; import 'pages/read_page.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  // device_id 免注册登录（对标 index.html init()）
  // 失败不阻塞 UI：后端未启动时首页错误态+重试自愈兜底
  try {
    await Api.init();
  } catch (_) {}
  runApp(const TonglurenApp());
}

class TonglurenApp extends StatelessWidget {
  const TonglurenApp({super.key});
  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<int>(
      valueListenable: themeIndex,
      builder: (context, i, child) => MaterialApp(
        title: '同路人',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
          useMaterial3: true,
          colorScheme: ColorScheme.fromSeed(
              seedColor: themes[i].ac, brightness: Brightness.dark),
          scaffoldBackgroundColor: themes[i].bg,
        ),
        home: const BookIntroPage(),
        routes: {'/intro': (_) => const BookIntroPage(), '/toc': (_) => const BookTocPage(), '/role': (_) => const RolePage(), '/read': (_) => const ReadPage()},
      ),
    );
  }
}
