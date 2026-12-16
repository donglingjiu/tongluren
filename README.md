# 同路人 TongLuRen
AI陪伴 + 户外剧情对话游戏。三个差异化杠杆：共同经历记忆 / 语言风格同化 / 户外剧情。

## 本地运行（Windows PowerShell，无需 Docker）
1. cd $HOME\tongluren\backend
2. .venv\Scripts\python.exe -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
3. 编辑 backend\.env 填入 DEEPSEEK_API_KEY
4. .venv\Scripts\python.exe scripts\seed.py
5. .venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
6. 浏览器打开 http://localhost:8000

## 改代码前必读
AI_CONTEXT.md
