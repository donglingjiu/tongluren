# -*- coding: utf-8 -*-
"""dump_repo2：作用域修复（global buf/manifest + extend 替代 +=）"""
import io, os, glob

ROOT = r'C:\Users\ghfan\tongluren'
OUT = os.path.join(ROOT, 'repo_dump.txt')
buf, manifest, total = [], [], 0

def dump(base, pattern):
    global total, buf, manifest          # 修复①：三个全局全声明
    files = [f for f in glob.glob(os.path.join(base, pattern), recursive=True)
             if not any(x in f for x in ('build', '.dart_tool', '.git', 'node_modules', '__pycache__'))]
    for f in sorted(files):
        rel = os.path.relpath(f, ROOT)
        try:
            lines = io.open(f, encoding='utf-8', errors='replace').read().splitlines()
        except Exception as e:
            lines = ['<读取失败: %s>' % e]
        total += len(lines)
        manifest.append((rel, len(lines)))
        buf.append('\n' + '='*72 + '\n### FILE: ' + rel + '  (' + str(len(lines)) + ' 行)\n' + '='*72)
        buf.extend(f'{i:4d}| {l}' for i, l in enumerate(lines, 1))   # 修复②：extend 非赋值

dump(os.path.join(ROOT, 'backend', 'app'), '**/*.py')
dump(os.path.join(ROOT, 'backend'), '**/*.json')
dump(os.path.join(ROOT, 'frontend', 'lib'), '**/*.dart')
dump(os.path.join(ROOT, 'frontend'), 'pubspec.yaml')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(buf))
print('===== 仓库文件清单 =====')
for rel, n in manifest:
    print('%5d 行  %s' % (n, rel))
print('\n总行数: %d  -> 已写盘 %s\n' % (total, OUT))
print('分段查看（每段 800 行，依次执行后贴回）:')
k = 0
while k < total:
    print('Get-Content C:\\Users\\ghfan\\tongluren\\repo_dump.txt | Select-Object -Skip %d -First 800' % k)
    k += 800
