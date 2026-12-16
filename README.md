# 同路人 TONGLUREN

AI 情感陪伴 × 户外旅行 —— 剧情驱动的角色陪伴应用（内测 v0.1）

## 核心特性
- 旅程中心首页：继续旅程 / 足迹统计 / 开启新旅程 / 共同经历（对标 HiWaifu 信息架构）
- 剧情节奏引擎：对话内嵌事件卡，轮数+好感度双门槛触发，里程碑自动写入记忆
- 场景化换装：GLM-4V 自动索引图库，按好感度/剧情状态切换 都市/山野/篝火 形象
- 小说式排版：旁白（括号斜体）+ 台词正文的沉浸式回复
- 长期记忆：共同经历向量检索 + 每20轮对话自动沉淀
- 语言风格同化：每50轮提取口头禅/语气特征，回复向用户收敛
- 创建角色：名字 / 人设 / 开场白 / 图库选形象

## 技术栈
FastAPI · SQLAlchemy · SQLite · 智谱 GLM-4-flash / GLM-4V / embedding-3 · 原生 JS/CSS/SVG（无前端框架）

## 本地运行
    cd backend
    python -m venv .venv
    .venv\Scripts\pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    Copy-Item .env.example .env    # 填入智谱 APIKey（open.bigmodel.cn 免费申请）
    .venv\Scripts\python.exe scripts\seed.py
    .venv\Scripts\python.exe -m uvicorn app.main:app --port 8000

浏览器打开 http://localhost:8000

## 素材管线
候选立绘丢入 tongluren\hero_in\ 后执行：
    .venv\Scripts\python.exe scripts\index_heroes.py
GLM-4V 自动识别角色/场景 → 白名单归一 → 改名入库 heroes\{su|zhou|man}_{scene}.png → 更新 manifest.json

## 路线图
- [x] v0.1：旅程中心 / 剧情引擎 / 场景换装 / 记忆 / 风格同化 / 创建角色
- [ ] 自建角色形象上传（复用 GLM-4V 索引管线）
- [ ] 风格同化 50 轮自动验证
- [ ] 每角色专属剧情线 / 情绪级表情资产
