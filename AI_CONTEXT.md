# AI_CONTEXT.md - 本仓库"宪法"，任何 AI 会话/开发者动手前必读

## 工程约定
1. 一切变更以"可复制粘贴执行"的指令交付；Windows 本地用 PowerShell，路径一律绝对路径。
2. 新功能先对照上线验收清单，清单外 = 后置，禁止顺手实现。
3. 支付零实现，唯一占位 users.is_pro。

## 项目一句话
以户外探险为场景、以"共同经历"为情感锚点、能学习用户说话方式的 AI 陪伴剧情游戏。

## 三条产品原则（重构不得破坏）
1. 共同经历记忆是一等公民（MemoryEntry 表，embedding 存 JSON + Python 余弦检索）-> memory_service.py
2. 语言风格同化有总开关且用户可关（合规红线）-> style_service.py
3. 成本红线：免费 10 轮/天，硬拦截在 chat_service.send_message 入口

## 明确不做
实时AI视频 / 3D编辑器 / B2G / ASR / UGC优先 / 支付(后置)
首发上限：15 角色 / 2 主线；方言范围：普通话口语+儿化音

## 环境差异
本地 = SQLite（零安装，公司电脑无 Docker）；生产 = PostgreSQL（云服务器 Docker）。
仅靠 DATABASE_URL 环境变量切换，代码完全一致，勿引入任何数据库专属扩展。

## 代码导读
| 改什么 | 文件 |
|---|---|
| 对话流程/配额 | app/services/chat_service.py |
| 记忆写入/检索 | app/services/memory_service.py |
| 风格提取/融合度 | app/services/style_service.py |
| API 契约 | app/api.py（对应 app/web/index.html） |

## 上线验收清单（M1）
公网HTTPS可访问 / 陌生人打开即玩 / 三创新点生效 / 免费10轮硬生效 / 可备份 / /privacy 可访问

## 2026-12-17 · 部署形态变更（组P2 · 用户授权原版退役）
- **单服务单端口**：FastAPI 挂载 frontend/build/web（html=True）接管根路径——uvicorn 即完整产品
- **原版退役**：backend 下 index.html → index.html.v1.bak（git 留档可回滚）；其"结伴空白"渲染 bug 随退役关闭（诊断收官：POST /api/conversations 200 全绿，纯原版渲染层问题）
- **开发期双服务保留**：flutter run（随机端口）+ uvicorn(8000) 跨源开发，CORS allow * 必需；生产单源
- **契约实证**：api.dart v0.7 与原版 17 端点同源；POST /api/conversations 实测 200——创建对话不依赖 LLM key
- **Live2D 路线**：web/index.html 曾引 pixi-live2d-display 但缺 Cubism2 runtime（Console 实锤）→ P2 临时移除引用（备份 index.html.pre-v.bak）；组 V1 以 Cubism 4（live2dcubismcore）全套重布
