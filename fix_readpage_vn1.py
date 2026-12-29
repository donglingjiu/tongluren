# -*- coding: utf-8 -*-
"""fix_readpage_vn1：四针——遮罩减重/选项纵向分支卡/选项时隐藏输入/typing文案"""
import io, shutil
P = r'C:\Users\ghfan\tongluren\frontend\lib\pages\read_page.dart'
shutil.copy(P, P + '.bak_vn1')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')
lines = t.splitlines()
assert len(lines) >= 354, f'行数异常: {len(lines)}'

# ③ 选项时隐藏输入行（L323 前插，自动继承原行缩进）
assert 'Row(children: [' in lines[322], '③ 行323 校验失败: ' + lines[322][:60]
indent = lines[322][:len(lines[322]) - len(lines[322].lstrip())]
lines[322:322] = [indent + 'if (_choices.isEmpty)']
print('[OK] ③ 选项出现时隐藏输入行')

# ② 选项段整换（L305-321）：横向36条 → 纵向烫金分支卡
assert '_choices.isNotEmpty' in lines[304] and 'OutlinedButton' in ''.join(lines[311:312]), '② 校验失败'
NEW = '''    if (_choices.isNotEmpty)
      Column(children: [
        for (var i = 0; i < _choices.length; i++)
          Container(
            width: double.infinity,
            margin: const EdgeInsets.only(bottom: 10),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(8),
              border: Border.all(color: AppColors.gold.withOpacity(0.85), width: 1.1),
              color: AppColors.parchmentA.withOpacity(0.75),
            ),
            child: Material(
              color: Colors.transparent,
              child: InkWell(
                borderRadius: BorderRadius.circular(8),
                onTap: _sending ? null : () => _send(_choices[i]),
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 11),
                  child: Text(_choices[i],
                      style: const TextStyle(fontSize: 14, color: AppColors.inkDeep, height: 1.5)),
                ),
              ),
            ),
          ),
      ]),
'''.splitlines()
lines[304:321] = NEW
print('[OK] ② 选项纵向分支卡（全宽/烫金描边/羊皮纸底/14px）')

# ④ typing 文案（L242 后追加"正在落笔"）
assert 'CircularProgressIndicator' in lines[241], '④ 行242 校验失败'
lines[242:242] = [
  '    const SizedBox(width: 8),',
  "    const Text('正在落笔', style: TextStyle(fontSize: 12, color: AppColors.goldDim, letterSpacing: 2)),",
]
print('[OK] ④ typing 文案化')

t2 = '\n'.join(lines)
# ① 遮罩减重（逐字替换，值唯一）
OLD_M = 'withOpacity(0.35), Colors.black.withOpacity(0.65)'
assert OLD_M in t2, '① 遮罩锚未命中'
t2 = t2.replace(OLD_M, 'withOpacity(0.15), Colors.black.withOpacity(0.5)', 1)
print('[OK] ① 遮罩减重（场景透出）')

io.open(P, 'w', encoding='utf-8', newline='').write(t2)
print('[DONE] 四针落盘（备份 .bak_vn1）。flutter run 热重载生效。')
