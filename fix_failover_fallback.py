# -*- coding: utf-8 -*-
"""fix_failover_fallback：LLM 失败时 line 回合用预写原文兜底（剧情不断档）"""
import io, shutil
P = r'C:\Users\ghfan\tongluren\backend\app\services\chat_service.py'
shutil.copy(P, P + '.bak_fallback')
t = io.open(P, encoding='utf-8').read().replace('\r\n', '\n')
I4, I8, I12 = '    ', '        ', '            '

def patch(text, name, old, new):
    assert old in text, name + ' 未命中'
    print('[OK]', name)
    return text.replace(old, new, 1)

# 唯一锚：LLM 调用的 except 块（方案 D 后全文件仅此一处该三行结构）
t = patch(t, '锚1：except 改造为 line 预写兜底',
    I4 + 'except Exception:\n' + I8 + 'db.commit()\n' + I8 + 'raise',
    I4 + 'except Exception:\n'
    + I8 + 'if _round["mode"] != "line":\n'
    + I12 + 'db.commit()\n'
    + I12 + 'raise\n'
    + I8 + 'reply = _round["text"]  # 预写兜底：line 失败用预写原文，剧情不断档\n'
    + I8 + "print('[llm] fail -> 预写兜底 (line)')")

io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('[DONE] 落盘（备份 .bak_fallback）。重启 uvicorn 生效。')
