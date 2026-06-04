# 贡献指南

欢迎参与 LexBridge AI 的开发！

## 🚀 快速开始

```bash
# 1. 克隆仓库
git clone <repo-url>
cd lexbridge-ai

# 2. 前端
cd frontend && npm install && npm run dev

# 3. 后端（需要 Docker）
cd ../deploy && docker-compose up -d
```

## 📁 项目结构

```
lexbridge-ai/
├── docs/          # 架构文档 → 先读 01-architecture-design.md
├── frontend/      # Vue3 + TypeScript + Element Plus
├── backend/       # FastAPI + PostgreSQL + Milvus
└── deploy/        # Docker Compose
```

## 🔧 开发约定

### 前端
- Vue 组件使用 `<script setup lang="ts">`
- API 调用统一走 `src/api/` 模块
- 页面组件放 `src/views/<模块>/`
- 共享组件放 `src/components/<模块>/`
- Pinia store 按模块拆分

### 后端
- API 路由在 `app/api/v1/`
- 数据模型在 `app/models/`
- 业务逻辑在 `app/services/`
- AI Agent 在 `app/agents/`
- 引擎在 `app/engines/`

### 分支策略
- `main` — 稳定版本
- `dev` — 开发分支
- `feature/xxx` — 功能分支
- `fix/xxx` — 修复分支

## 📝 提交规范

```
feat: 添加术语批量导入功能
fix: 修复金额比对精度问题
docs: 更新 API 文档
refactor: 重构翻译引擎模块
style: 调整 Dashboard 样式
test: 添加比对引擎单元测试
```

## ✅ 提交前检查

```bash
# 前端
cd frontend
npm run build    # 确保能构建成功

# 后端
cd backend
pip install -r requirements.txt
pytest           # 确保测试通过
```
