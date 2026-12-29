# -*- coding: utf-8 -*-
import io, re, shutil

P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(P, P + '.bak_hotfix')          # 修复前快照，出问题可回滚
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')

# ---- H1：三条被挤到声明之后的 import，整体移回 POOL 声明之前 ----
IMP = ("import 'package:http/http.dart' as http;\n"
       "import '../design_system/tokens.dart';\n"
       "import '../design_system/widgets.dart';\n")
if IMP in t:
    t = t.replace(IMP, '', 1)                      # 原位摘除
    i = t.find('kFallbackLines')
    if i >= 0:
        ls = t.rfind('\n', 0, i) + 1               # POOL 声明行行首
    else:                                          # 兜底：第一个 import 之后
        k = t.find('import ')
        j = t.find('\n', k) if k >= 0 else -1
        ls = (j + 1) if j >= 0 else 0
    t = t[:ls] + IMP + t[ls:]                      # 重新落位
    print('[OK] H1：三条 import 移回声明之前')
else:
    print('[SKIP] H1：import 三连锚点未命中（可能已修复）')

# ---- H2：chapter_title/chapter_idx 解析块黏连两份 → 去重保留一份 ----
A_pat = (r"final ct = d\['chapter_title'\];\s*if \(ct is String && ct\.isNotEmpty\) _chapterTitle = ct;\s*"
         r"final ci = d\['chapter_idx'\];\s*if \(ci is num\) _chapter = ci\.toInt\(\);")
A = ("final ct = d['chapter_title']; if (ct is String && ct.isNotEmpty) _chapterTitle = ct; "
     "final ci = d['chapter_idx']; if (ci is num) _chapter = ci.toInt();")
pat = re.compile(A_pat + r'\s*' + A_pat)
t2 = pat.sub(A, t, count=1)
if t2 != t:
    t = t2
    print('[OK] H2：重复解析块已去重')
else:
    print('[SKIP] H2：未发现黏连重复块')

# ---- H3：duration 从 Text 参数表移回 SnackBar（补右括号让 Text 先闭合）----
OLD3 = "round() / 100}', duration: const Duration(seconds: 1))"
NEW3 = "round() / 100}'), duration: const Duration(seconds: 1))"
if OLD3 in t:
    t = t.replace(OLD3, NEW3, 1)
    print('[OK] H3：duration 归位 SnackBar')
elif NEW3 in t:
    print('[SKIP] H3：已修复')
else:
    print('[SKIP] H3：锚点未命中，请人工检查 Text/SnackBar 括号')

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('===== hotfix 落盘完成 =====')
