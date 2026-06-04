# LexBridge AI

> 多语种法律文书智能翻译与比对系统

## 🏛️ 项目简介

LexBridge AI 是一个面向跨国法律业务的专业级智能翻译与比对平台，整合 OCR 识别、大模型翻译、语义比对、术语管理等能力。

## 📁 项目结构

```
lexbridge-ai/
├── docs/                          # 架构设计文档
│   ├── 01-architecture-design.md  # 整体架构
│   ├── 02-api-design.md           # API 设计
│   └── 03-database-design.md      # 数据库设计
├── frontend/                      # Vue3 前端
├── backend/                       # FastAPI 后端
└── deploy/                        # Docker 部署配置
```

## 🚀 快速启动

### 前端

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

### 后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload   # http://localhost:8000
```

### Docker (推荐)

```bash
cd deploy
docker-compose up -d
```

## 📖 API 文档

启动后端后访问:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + Vite + Element Plus + Pinia + ECharts |
| 后端 | FastAPI + SQLAlchemy + PostgreSQL + Redis + Celery |
| AI | LLM (GPT-4o) + Milvus 向量检索 + Sentence Transformers |
| 存储 | MinIO (S3兼容) |
| 部署 | Docker + Docker Compose |

## 📄 核心功能

- **智能翻译**: 支持 10+ 语种双向翻译，法律术语约束
- **文档比对**: 逐句对齐、语义相似度、8 类问题检测
- **风险分析**: 责任主体/金额/日期/法律效力变化自动检测
- **术语管理**: 多语言法律术语库，AI 辅助构建
- **项目管理**: 全生命周期管理、任务分配、进度跟踪
- **工作流引擎**: 可编排的多级翻译审核流程

## 🔐 RBAC 角色

| 角色 | 权限范围 |
|------|---------|
| 超级管理员 | 全部权限 |
| 组织管理员 | 管理所属组织 |
| 高级译员 | 翻译/审核/术语管理 |
| 译员 | 翻译执行 |
| 审核员 | 翻译审核 |
| 项目经理 | 项目管理 |

## 📝 License

MIT
