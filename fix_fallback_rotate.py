# -*- coding: utf-8 -*-
"""fix_fallback_rotate：pickFallback 伪随机 -> 会话内递增轮换（绝不连续重复）"""
import io, shutil
P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(P, P + '.bak_fb')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

def patch(text, name, old, new):
    assert old in text, name + ' 未命中'
    print('[OK]', name)
    return text.replace(old, new, 1)

# 锚1：删顶层伪随机函数
t = patch(t, '锚1：删顶层 pickFallback',
    'String pickFallback() => kFallbackLines[DateTime.now().millisecondsSinceEpoch % kFallbackLines.length];\n', '')

# 锚2：State 内加计数器与轮换方法（挂靠 _turns 行，缩进 2 空格）
t = patch(t, '锚2：State 加 _fbIdx + _pickFallback',
    '  int _turns = 0;',
    '  int _turns = 0;\n'
    '  int _fbIdx = -1;\n'
    '  String _pickFallback() {\n'
    '    _fbIdx = (_fbIdx + 1) % kFallbackLines.length;\n'
    "    return kFallbackLines[_fbIdx];\n"
    '  }')

# 锚3：调用点全部指向新方法
assert 'pickFallback()' not in t.replace('_pickFallback()', ''), '锚3 存在未预期调用点'
t = t.replace('pickFallback()', '_pickFallback()')
print('[OK] 锚3：调用点 -> _pickFallback()')

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 落盘（备份 .bak_fb）。flutter run 重载生效。')
