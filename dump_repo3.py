# -*- coding: utf-8 -*-
"""dump_repo3：重新全量拉仓（UTF-8 带行号，排除 .bak / build / pycache）——原文级精准落针用"""
import io, os, glob
ROOT = r'C:\Users\ghfan\tongluren'
OUT = os.path.join(ROOT, 'repo_dump3.txt')
buf, manifest, total = [], [], 0

def dump(base, pattern):
    global total, buf, manifest
    files = [f for f in glob.glob(os.path.join(base, pattern), recursive=True)
             if not any(x in f for x in ('.git', os.sep+'build'+os.sep, '.dart_tool',
                                         '__pycache__', 'node_modules', '.bak'))]
    for f in files:
        try:
            t = io.open(f, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        rel = os.path.relpath(f, ROOT)
        n = t.count('\n') + 1
        total += n
        manifest.append(f'{rel}  ({n} 行)')
        buf.append(f'\n{"="*70}\nFILE: {rel}  ({n} 行)\n{"="*70}\n')
        for i, line in enumerate(t.splitlines(), 1):
            buf.append(f'{i:4d}| {line}')

dump(os.path.join(ROOT, 'backend'), '**/*.py')
dump(os.path.join(ROOT, 'backend'), '**/*.json')
dump(os.path.join(ROOT, 'frontend', 'lib'), '**/*.dart')
dump(os.path.join(ROOT, 'frontend'), 'pubspec.yaml')
dump(os.path.join(ROOT, 'frontend', 'web'), '*.html')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(buf) + '\n\n==== MANIFEST ====\n' + '\n'.join(manifest) + f'\n\nTOTAL: {total} 行')
print(f'[OK] {OUT} — {total} 行 / {len(manifest)} 文件')
print('总目录（MANIFEST 在文件尾部）:')
print('\n'.join(manifest))
