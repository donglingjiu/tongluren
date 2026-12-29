# -*- coding: utf-8 -*-
"""inspect_dart_full：read_page.dart 全景——调用点 / State 字段区 / 挂靠点确认"""
import io, re
P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
lines = io.open(P, encoding='utf-8').read().replace('\r\n', '\n').splitlines()
print(f'===== 总行数 {len(lines)} =====')

print('===== pickFallback 出现位置全景 =====')
for i, l in enumerate(lines, 1):
    if 'pickFallback' in l:
        print(f'L{i}: {l}')

print('===== 类声明与字段区 =====')
for i, l in enumerate(lines, 1):
    if ('class ' in l) or ('State<' in l) or re.match(r'\s+(int|String|double|List|bool|Map)[\s<]', l) and '=' in l and ';' in l and '_fb' not in l:
        print(f'L{i}: {l}')

print('===== int _turns 声明（含唯一性） =====')
hits = [i for i, l in enumerate(lines, 1) if 'int _turns' in l]
print(f'出现 {len(hits)} 处: {hits}')

print('===== 调用点上下文（前后6行） =====')
for i, l in enumerate(lines, 1):
    if re.search(r'(?<!_)pickFallback\(\)', l) and 'String pickFallback' not in l:
        print(f'--- L{i} 附近 ---')
        for j in range(max(0, i-6), min(i+5, len(lines))):
            print(f'{j+1}: {lines[j]}')
