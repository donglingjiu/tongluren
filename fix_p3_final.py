# -*- coding: utf-8 -*-
import io
P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
t = io.open(P, encoding='utf-8').read()

# Db 精修：502 占位 → 话术池（截图证实单一文案重复）
OLD = "'text': '（信号不好，她的话被雨声盖过了——稍后再试）'"
NEW = "'text': pickFallback()"
if OLD in t:
    t = t.replace(OLD, NEW, 1); print('[OK] Db：502占位→话术池')
elif "pickFallback())" in t:
    print('[SKIP] Db：已应用')
else:
    print('[SKIP] Db：锚点未命中')

# Dc：_pick 缺失默认值 '……' → 话术池
OLD2 = "_pick(d, ['reply'], '……')"
if OLD2 in t:
    t = t.replace(OLD2, "_pick(d, ['reply'], pickFallback())", 1); print('[OK] Dc：_pick默认值→话术池')

# F：好感实时变化浮层（在 aff 更新处 diff）
OLD3 = "if (aff is num) _affinity = aff.toDouble().clamp(0.0, 1.0);"
NEW3 = ("if (aff is num) { final _prev = _affinity; _affinity = aff.toDouble().clamp(0.0, 1.0); "
        "if ((_affinity - _prev).abs() >= 0.01 && mounted) { "
        "ScaffoldMessenger.of(context).showSnackBar(SnackBar("
        "content: Text('好感 ${_affinity > _prev ? '+' : ''}${((_affinity - _prev) * 100).round() / 100}', "
        "duration: const Duration(seconds: 1)))); } }")
if OLD3 in t:
    t = t.replace(OLD3, NEW3, 1); print('[OK] F：好感变化浮层')
else:
    print('[SKIP] F：锚点未命中')
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('===== P3 收尾完成 =====')
