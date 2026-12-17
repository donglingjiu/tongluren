// ═══ 同路人 · app.dart —— 应用壳（v0.7 组O续：tabIndex 全局切页 · Backdrop 常驻）═══
import 'package:flutter/material.dart';
import 'theme.dart';
import 'fx/backdrop.dart';
import 'pages/pages.dart';

class AppShell extends StatelessWidget {
  const AppShell({super.key});
  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<int>(
      valueListenable: tabIndex,
      builder: (context, i, _) => Scaffold(
        backgroundColor: Colors.transparent,
        extendBody: true,
        body: Backdrop(
          child: IndexedStack(index: i, children: const [
            HomePage(), RosterPage(), ChatPage(), MePage(),
          ]),
        ),
        bottomNavigationBar: BottomNavigationBar(
          currentIndex: i,
          onTap: (n) => tabIndex.value = n,
          type: BottomNavigationBarType.fixed,
          backgroundColor: Colors.black.withOpacity(.45),
          selectedItemColor: themes[i % themes.length].ac,
          unselectedItemColor: Colors.white.withOpacity(.45),
          selectedFontSize: 12, unselectedFontSize: 11,
          items: const [
            BottomNavigationBarItem(icon: Icon(Icons.home_rounded), label: '首页'),
            BottomNavigationBarItem(icon: Icon(Icons.explore_rounded), label: '角色'),
            BottomNavigationBarItem(icon: Icon(Icons.chat_bubble_rounded), label: '对话'),
            BottomNavigationBarItem(icon: Icon(Icons.person_rounded), label: '我的'),
          ],
        ),
      ),
    );
  }
}
