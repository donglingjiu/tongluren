# -*- coding: utf-8 -*-
"""fix_fallback_rotate v2：_fbNext 改名 + regex 负向后顾 + 终验写盘前最后一步"""
import io, shutil, re
P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(P, P + '.bak_fb2')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

def patch(text, name, old, new):
    assert old in text, name + ' 未命中'
    print('[OK]', name)
    return text.replace(old, new, 1)

t = patch(t, '锚1：删顶层 pickFallback',
    'String pickFallback() => kFallbackLines[DateTime.now().millisecondsSinceEpoch % kFallbackLines.length];\n', '')

t = patch(t, '锚2：State 加 _fbIdx + _fbNext（改名避开子串陷阱）',
    '  int _turns = 0;',
    '  int _turns = 0;\n'
    '  int _fbIdx = -1;\n'
    '  String _fbNext() {\n'
    '    _fbIdx = (_fbIdx + 1) % kFallbackLines.length;\n'
    "    return kFallbackLines[_fbIdx];\n"
    '  }')

n = len(re.findall(r'(?<!_)pickFallback\(\)', t))
assert n > 0, '未发现裸调用点——请人工确认'
t = re.sub(r'(?<!_)pickFallback\(\)', '_fbNext()', t)
print(f'[OK] 锚3：裸调用点替换 {n} 处 -> _fbNext()')

residual = re.findall(r'(?<!_)pickFallback\(\)', t)   # 终验=写盘前最后一步
assert not residual, f'终验失败，残留: {residual}'
print('[OK] 终验：无残留')

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 落盘（备份 .bak_fb2）。flutter run 热重载生效。')
