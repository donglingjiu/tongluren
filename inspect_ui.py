# -*- coding: utf-8 -*-
"""inspect_ui：前端 UI 全景——页面清单/read_page 结构/主题常量/依赖"""
import io, os, glob, re
BASE = r'C:\Users\ghfan\tongluren\frontend'

print('===== pubspec.yaml =====')
print(io.open(BASE + r'\pubspec.yaml', encoding='utf-8').read())

print('===== lib 目录全景 =====')
for f in glob.glob(BASE + r'\lib\**\*.dart', recursive=True):
    n = len(io.open(f, encoding='utf-8').read().splitlines())
    print(f'{os.path.relpath(f, BASE + chr(92) + "lib")}  ({n} 行)')

print('===== read_page.dart 结构扫描 =====')
P = BASE + r'\lib\pages\read_page.dart'
lines = io.open(P, encoding='utf-8').read().splitlines()
print(f'总行数 {len(lines)}')
for i, l in enumerate(lines, 1):
    s = l.strip()
    if re.match(r'(class |Widget |void |Future|String |Color |static const|@override)', s) and not s.startswith('//'):
        print(f'L{i}: {s[:100]}')

print('===== 消息渲染分支（role 判断段） =====')
for i, l in enumerate(lines, 1):
    if re.search(r"role\s*==", l):
        for j in range(max(0,i-3), min(i+12, len(lines))):
            print(f'L{j+1}: {lines[j]}')
        print('---')

print('===== 颜色/主题常量 =====')
for i, l in enumerate(lines, 1):
    if re.search(r'Color\(0x|ThemeData|TextStyle\(|fontSize', l):
        print(f'L{i}: {l.strip()[:110]}')
