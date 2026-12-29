# -*- coding: utf-8 -*-
"""dump_repo：全量拉仓写盘 repo_dump.txt（带行号）——供整体架构分析"""
import io, os, glob

ROOT = r'C:\Users\ghfan\tongluren'
OUT = os.path.join(ROOT, 'repo_dump.txt')
buf, manifest, total = [], [], 0

def dump(base, pattern):
    global total
    files = [f for f in glob.glob(os.path.join(base, pattern), recursive=True)
             if not any(x in f for x in ('build', '.dart_tool', '.git', 'node_modules', '__pycache__'))]
    for f in sorted(files):
        rel = os.path.relpath(f, ROOT)
        try:
            lines = io.open(f, encoding='utf-8', errors='replace').read().splitlines()
        except Exception as e:
            lines = [f'<读取失败: {e}>']
        total += len(lines)
        manifest.append((rel, len(lines)))
        buf.append(f'\n{"="*72}\n### FILE: {rel}  ({len(lines)} 行)\n{"="*72}')
        buf += [f'{i:4d}| {l}' for i, l in enumerate(lines, 1)]

dump(os.path.join(ROOT, 'backend', 'app'), '**/*.py')          # 后端全部
dump(os.path.join(ROOT, 'backend'), '**/*.json')               # 剧本/数据
dump(os.path.join(ROOT, 'frontend', 'lib'), '**/*.dart')       # 前端全部
dump(os.path.join(ROOT, 'frontend'), 'pubspec.yaml')           # 依赖清单

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(buf))
print('===== 仓库文件清单 =====')
for rel, n in manifest:
    print(f'{n:5d} 行  {rel}')
print(f'\n总行数: {total}  → 已写盘 {OUT}\n')
print('分段查看指令（每段 800 行，依次执行后把输出贴回）:')
for k in range(0, 8000, 800):
    print(f'Get-Content C:\\Users\\ghfan\\tongluren\\repo_dump.txt | Select-Object -Skip {k} -First 800')
    if k + 800 > total: break
