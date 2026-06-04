# LexBridge AI —— 多语种法律文书智能翻译与比对系统

## 架构设计文档 v1.0

---

# 一、项目概述

## 1.1 项目定位

LexBridge AI 是一个面向跨国法律业务的专业级智能翻译与比对平台。系统整合 OCR 识别、大模型翻译、语义比对、术语管理等能力，为律师事务所、跨国企业法务部门、政府涉外法律机构提供一站式法律文书处理解决方案。

## 1.2 核心能力

| 能力模块 | 描述 |
|---------|------|
| 智能翻译 | 支持中/英/日/韩/法/德/西/葡/俄/阿 10+语种双向翻译，融合法律术语库 |
| 文档比对 | 原文/译文逐句对齐、语义相似度、术语一致性、漏译/增译/误译检测 |
| 风险分析 | 责任主体变化、金额变化、日期变化、法律效力变化自动检测 |
| 术语管理 | 多语言法律术语库，支持团队协作、版本管理、AI辅助构建 |
| 项目管理 | 翻译项目全生命周期管理，支持任务分配、进度跟踪、质量审核 |
| 工作流引擎 | 可编排的翻译审批流程，支持多级审核与版本回溯 |

---

# 二、项目目录结构

## 2.1 整体结构

```
lexbridge-ai/
├── docs/                           # 📚 文档
│   ├── 01-architecture-design.md   # 架构设计文档（本文档）
│   ├── 02-api-design.md            # API 接口设计
│   ├── 03-database-design.md       # 数据库设计
│   ├── 04-deployment-guide.md      # 部署指南
│   └── 05-user-manual.md           # 用户手册
│
├── frontend/                       # 🎨 Vue3 前端
│   ├── public/
│   │   └── favicon.ico
│   ├── src/
│   │   ├── api/                    # API 请求层
│   │   │   ├── index.ts            # Axios 实例与拦截器
│   │   │   ├── auth.ts             # 认证接口
│   │   │   ├── translation.ts      # 翻译接口
│   │   │   ├── compare.ts          # 比对接口
│   │   │   ├── terminology.ts      # 术语库接口
│   │   │   ├── risk.ts             # 风险分析接口
│   │   │   ├── project.ts          # 项目接口
│   │   │   ├── workflow.ts         # 工作流接口
│   │   │   ├── admin.ts            # 管理后台接口
│   │   │   └── types/              # 接口类型定义
│   │   │       ├── auth.d.ts
│   │   │       ├── translation.d.ts
│   │   │       ├── compare.d.ts
│   │   │       ├── terminology.d.ts
│   │   │       ├── risk.d.ts
│   │   │       ├── project.d.ts
│   │   │       └── common.d.ts
│   │   │
│   │   ├── assets/                 # 静态资源
│   │   │   ├── images/
│   │   │   ├── icons/
│   │   │   └── styles/
│   │   │       ├── variables.scss  # SCSS 变量
│   │   │       ├── global.scss     # 全局样式
│   │   │       └── element-override.scss  # Element Plus 覆写
│   │   │
│   │   ├── components/             # 通用组件
│   │   │   ├── common/             # 基础组件
│   │   │   │   ├── AppBreadcrumb.vue
│   │   │   │   ├── AppHeader.vue
│   │   │   │   ├── AppSidebar.vue
│   │   │   │   ├── AppFooter.vue
│   │   │   │   ├── UserAvatar.vue
│   │   │   │   ├── NotificationBell.vue
│   │   │   │   ├── LangSwitch.vue
│   │   │   │   └── ThemeToggle.vue
│   │   │   ├── translation/        # 翻译模块组件
│   │   │   │   ├── FileUploader.vue
│   │   │   │   ├── TranslationPanel.vue
│   │   │   │   ├── LanguageSelector.vue
│   │   │   │   ├── TranslationResult.vue
│   │   │   │   ├── SegmentEditor.vue
│   │   │   │   ├── TranslationHistory.vue
│   │   │   │   └── GlossaryHighlighter.vue
│   │   │   ├── compare/            # 比对模块组件
│   │   │   │   ├── CompareViewer.vue
│   │   │   │   ├── DiffHighlighter.vue
│   │   │   │   ├── AlignmentView.vue
│   │   │   │   ├── SimilarityChart.vue
│   │   │   │   ├── IssueList.vue
│   │   │   │   └── CompareReport.vue
│   │   │   ├── terminology/        # 术语库模块组件
│   │   │   │   ├── TermTable.vue
│   │   │   │   ├── TermEditor.vue
│   │   │   │   ├── TermImport.vue
│   │   │   │   ├── TermCategory.vue
│   │   │   │   └── TermSearch.vue
│   │   │   ├── risk/               # 风险分析组件
│   │   │   │   ├── RiskDashboard.vue
│   │   │   │   ├── RiskItem.vue
│   │   │   │   ├── RiskMatrix.vue
│   │   │   │   └── RiskReport.vue
│   │   │   ├── project/            # 项目管理组件
│   │   │   │   ├── ProjectCard.vue
│   │   │   │   ├── ProjectForm.vue
│   │   │   │   ├── TaskBoard.vue
│   │   │   │   ├── TaskCard.vue
│   │   │   │   ├── ProgressTracker.vue
│   │   │   │   └── TeamMember.vue
│   │   │   └── charts/             # 图表组件
│   │   │       ├── LineChart.vue
│   │   │       ├── BarChart.vue
│   │   │       ├── PieChart.vue
│   │   │       └── HeatMap.vue
│   │   │
│   │   ├── composables/            # 组合式函数
│   │   │   ├── useAuth.ts
│   │   │   ├── usePermission.ts
│   │   │   ├── useTranslation.ts
│   │   │   ├── useCompare.ts
│   │   │   ├── useTerminology.ts
│   │   │   ├── useRisk.ts
│   │   │   ├── useProject.ts
│   │   │   ├── useWorkflow.ts
│   │   │   ├── useWebSocket.ts
│   │   │   └── useI18n.ts
│   │   │
│   │   ├── layouts/                # 布局
│   │   │   ├── DefaultLayout.vue
│   │   │   ├── AuthLayout.vue
│   │   │   └── AdminLayout.vue
│   │   │
│   │   ├── router/                 # 路由
│   │   │   ├── index.ts
│   │   │   ├── routes.ts
│   │   │   └── guards.ts
│   │   │
│   │   ├── store/                  # Pinia 状态管理
│   │   │   ├── index.ts
│   │   │   ├── auth.ts
│   │   │   ├── app.ts
│   │   │   ├── translation.ts
│   │   │   ├── compare.ts
│   │   │   ├── terminology.ts
│   │   │   ├── risk.ts
│   │   │   ├── project.ts
│   │   │   └── notification.ts
│   │   │
│   │   ├── views/                  # 页面
│   │   │   ├── auth/
│   │   │   │   ├── Login.vue
│   │   │   │   ├── Register.vue
│   │   │   │   └── ForgotPassword.vue
│   │   │   ├── dashboard/
│   │   │   │   └── Dashboard.vue
│   │   │   ├── translation/
│   │   │   │   ├── TranslationCenter.vue
│   │   │   │   ├── TranslationDetail.vue
│   │   │   │   └── TranslationHistory.vue
│   │   │   ├── compare/
│   │   │   │   ├── CompareCenter.vue
│   │   │   │   ├── CompareDetail.vue
│   │   │   │   └── CompareReport.vue
│   │   │   ├── terminology/
│   │   │   │   ├── TerminologyCenter.vue
│   │   │   │   ├── TermDetail.vue
│   │   │   │   └── TermImport.vue
│   │   │   ├── risk/
│   │   │   │   ├── RiskCenter.vue
│   │   │   │   └── RiskReport.vue
│   │   │   ├── project/
│   │   │   │   ├── ProjectCenter.vue
│   │   │   │   ├── ProjectDetail.vue
│   │   │   │   └── ProjectCreate.vue
│   │   │   ├── workflow/
│   │   │   │   ├── WorkflowCenter.vue
│   │   │   │   └── WorkflowDetail.vue
│   │   │   ├── admin/
│   │   │   │   ├── AdminDashboard.vue
│   │   │   │   ├── UserManagement.vue
│   │   │   │   ├── RoleManagement.vue
│   │   │   │   ├── SystemSettings.vue
│   │   │   │   ├── AuditLog.vue
│   │   │   │   └── LicenseManagement.vue
│   │   │   ├── profile/
│   │   │   │   └── UserProfile.vue
│   │   │   └── error/
│   │   │       ├── 403.vue
│   │   │       └── 404.vue
│   │   │
│   │   ├── utils/                  # 工具函数
│   │   │   ├── request.ts
│   │   │   ├── auth.ts
│   │   │   ├── format.ts
│   │   │   ├── validate.ts
│   │   │   └── constants.ts
│   │   │
│   │   ├── App.vue
│   │   ├── main.ts
│   │   └── env.d.ts
│   │
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   ├── vite.config.ts
│   └── .env.example
│
├── backend/                        # 🐍 FastAPI 后端
│   ├── alembic/                    # 数据库迁移
│   │   ├── versions/
│   │   ├── env.py
│   │   └── alembic.ini
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI 入口
│   │   ├── config.py               # 配置管理
│   │   ├── database.py             # 数据库连接
│   │   ├── dependencies.py         # 依赖注入
│   │   │
│   │   ├── api/                    # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py       # 路由聚合
│   │   │   │   ├── auth.py         # 认证接口
│   │   │   │   ├── users.py        # 用户接口
│   │   │   │   ├── translation.py  # 翻译接口
│   │   │   │   ├── compare.py      # 比对接口
│   │   │   │   ├── terminology.py  # 术语库接口
│   │   │   │   ├── risk.py         # 风险分析接口
│   │   │   │   ├── projects.py     # 项目接口
│   │   │   │   ├── workflow.py     # 工作流接口
│   │   │   │   ├── admin.py        # 管理接口
│   │   │   │   └── upload.py       # 文件上传接口
│   │   │   │
│   │   │   └── deps.py             # API 依赖
│   │   │
│   │   ├── core/                   # 核心模块
│   │   │   ├── __init__.py
│   │   │   ├── security.py         # JWT + 密码哈希
│   │   │   ├── permissions.py      # RBAC 权限
│   │   │   ├── events.py           # 事件系统
│   │   │   └── logging.py          # 日志配置
│   │   │
│   │   ├── models/                 # SQLAlchemy 模型
│   │   │   ├── __init__.py
│   │   │   ├── base.py             # 基础模型
│   │   │   ├── user.py
│   │   │   ├── role.py
│   │   │   ├── translation.py
│   │   │   ├── compare.py
│   │   │   ├── terminology.py
│   │   │   ├── risk.py
│   │   │   ├── project.py
│   │   │   ├── workflow.py
│   │   │   └── audit.py
│   │   │
│   │   ├── schemas/                # Pydantic 模型
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── user.py
│   │   │   ├── translation.py
│   │   │   ├── compare.py
│   │   │   ├── terminology.py
│   │   │   ├── risk.py
│   │   │   ├── project.py
│   │   │   ├── workflow.py
│   │   │   └── common.py
│   │   │
│   │   ├── services/               # 业务逻辑层
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── user_service.py
│   │   │   ├── translation_service.py
│   │   │   ├── ocr_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── compare_service.py
│   │   │   ├── alignment_service.py
│   │   │   ├── terminology_service.py
│   │   │   ├── risk_service.py
│   │   │   ├── project_service.py
│   │   │   ├── workflow_service.py
│   │   │   ├── file_service.py
│   │   │   └── notification_service.py
│   │   │
│   │   ├── agents/                 # AI Agent 模块
│   │   │   ├── __init__.py
│   │   │   ├── base_agent.py       # Agent 基类
│   │   │   ├── translation_agent.py
│   │   │   ├── compare_agent.py
│   │   │   ├── risk_agent.py
│   │   │   └── terminology_agent.py
│   │   │
│   │   ├── engines/                # 引擎层
│   │   │   ├── __init__.py
│   │   │   ├── translation_engine.py
│   │   │   ├── compare_engine.py
│   │   │   ├── alignment_engine.py
│   │   │   └── risk_engine.py
│   │   │
│   │   ├── tasks/                  # Celery 异步任务
│   │   │   ├── __init__.py
│   │   │   ├── celery_app.py
│   │   │   ├── translation_tasks.py
│   │   │   ├── compare_tasks.py
│   │   │   ├── risk_tasks.py
│   │   │   └── export_tasks.py
│   │   │
│   │   └── utils/                  # 工具
│   │       ├── __init__.py
│   │       ├── file_utils.py
│   │       ├── text_utils.py
│   │       └── response.py
│   │
│   ├── tests/                      # 测试
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_translation.py
│   │   └── test_compare.py
│   │
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── deploy/                         # 🚀 部署配置
│   ├── docker-compose.yml
│   ├── docker-compose.prod.yml
│   ├── nginx/
│   │   └── nginx.conf
│   ├── redis/
│   │   └── redis.conf
│   ├── postgres/
│   │   └── init.sql
│   └── minio/
│       └── policy.json
│
└── README.md
```

---

# 三、数据库 ER 图设计

## 3.1 核心实体关系

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        LexBridge AI 数据库 ER 图                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────┐       ┌──────────────┐       ┌───────────────┐               │
│  │   User   │───┬───│  UserRole    │───┬───│     Role      │               │
│  └──────────┘   │   └──────────────┘   │   └───────────────┘               │
│       │         │                      │        │                           │
│       │         │                      │   ┌────┴────┐                      │
│       │         │                      │   │Permission│                      │
│       │         │                      │   └─────────┘                      │
│       │         │                      │                                     │
│       │    ┌────┴──────┐        ┌──────┴──────┐                             │
│       ├────│  Project  │◄───────│ProjectMember│                             │
│       │    └───────────┘        └─────────────┘                             │
│       │         │                                                            │
│       │    ┌────┴────────┐                                                  │
│       │    │Translation   │──────┬──────┐                                    │
│       │    │   Task       │      │      │                                    │
│       │    └──────────────┘      │      │                                    │
│       │         │                │      │                                    │
│       │    ┌────┴────────┐  ┌────┴──┐ ┌─┴──────────┐                       │
│       │    │Translation   │  │Segment│ │Translation  │                       │
│       │    │  Segment     │  │       │ │  Memory     │                       │
│       │    └──────────────┘  └───────┘ └─────────────┘                       │
│       │                                                                      │
│       │    ┌───────────┐       ┌───────────┐                                │
│       ├────│  Compare  │───────│  Compare  │                                │
│       │    │   Task    │       │   Issue   │                                │
│       │    └───────────┘       └───────────┘                                │
│       │         │                                                            │
│       │    ┌────┴────────┐                                                  │
│       │    │  Alignment  │                                                  │
│       │    │    Pair     │                                                  │
│       │    └─────────────┘                                                  │
│       │                                                                      │
│       │    ┌───────────┐       ┌───────────┐       ┌──────────┐            │
│       ├────│   Risk    │───────│RiskFinding│───────│RiskRule  │            │
│       │    │  Analysis │       └───────────┘       └──────────┘            │
│       │    └───────────┘                                                    │
│       │                                                                      │
│       │    ┌────────────┐      ┌────────────┐      ┌──────────┐            │
│       └────│ Terminology│──────│TermEntry   │──────│TermCategory│           │
│            │   Base     │      └────────────┘      └──────────┘            │
│            └────────────┘                                                   │
│                                                                              │
│  ┌──────────┐      ┌────────────┐      ┌────────────┐                      │
│  │ Workflow │──────│WorkflowStep│──────│WorkflowLog │                      │
│  └──────────┘      └────────────┘      └────────────┘                      │
│                                                                              │
│  ┌──────────┐                                                               │
│  │AuditLog  │                                                               │
│  └──────────┘                                                               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 3.2 核心表结构概览

### 用户与权限
| 表名 | 说明 | 核心字段 |
|------|------|---------|
| `users` | 用户表 | id, username, email, password_hash, full_name, org_id, is_active, created_at |
| `roles` | 角色表 | id, name, code, description, is_system |
| `user_roles` | 用户角色关联 | user_id, role_id |
| `permissions` | 权限表 | id, name, code, resource, action, description |
| `role_permissions` | 角色权限关联 | role_id, permission_id |
| `organizations` | 组织/律所 | id, name, code, parent_id, type |

### 翻译模块
| 表名 | 说明 | 核心字段 |
|------|------|---------|
| `translation_tasks` | 翻译任务 | id, project_id, name, source_lang, target_lang, source_file, status, translator_id, reviewer_id, created_at |
| `translation_segments` | 翻译片段 | id, task_id, segment_index, source_text, translated_text, status, confidence_score |
| `translation_memories` | 翻译记忆 | id, source_lang, target_lang, source_hash, source_text, target_text, usage_count |
| `translation_glossaries` | 翻译词汇表 | id, task_id, term_entry_id, is_applied |

### 比对模块
| 表名 | 说明 | 核心字段 |
|------|------|---------|
| `compare_tasks` | 比对任务 | id, project_id, source_text_id, target_text_id, status, created_at |
| `alignment_pairs` | 对齐句对 | id, task_id, source_segment, target_segment, similarity_score, alignment_type |
| `compare_issues` | 比对问题 | id, task_id, pair_id, issue_type, severity, description, suggestion |

### 风险分析模块
| 表名 | 说明 | 核心字段 |
|------|------|---------|
| `risk_analyses` | 风险分析 | id, project_id, compare_task_id, status, risk_score, created_at |
| `risk_findings` | 风险发现 | id, analysis_id, rule_id, finding_type, severity, source_text, target_text, description |
| `risk_rules` | 风险规则 | id, name, category, pattern, description, severity, is_active |

### 术语库模块
| 表名 | 说明 | 核心字段 |
|------|------|---------|
| `terminology_bases` | 术语库 | id, name, description, owner_id, org_id, is_public |
| `term_entries` | 术语条目 | id, base_id, category_id, source_term, target_terms(JSON), definition, domain, status |
| `term_categories` | 术语分类 | id, base_id, name, parent_id |

### 项目模块
| 表名 | 说明 | 核心字段 |
|------|------|---------|
| `projects` | 项目 | id, name, description, owner_id, org_id, source_lang, target_lang, status, deadline, created_at |
| `project_members` | 项目成员 | id, project_id, user_id, role |

### 工作流模块
| 表名 | 说明 | 核心字段 |
|------|------|---------|
| `workflows` | 工作流定义 | id, name, description, org_id, steps(JSON), is_active |
| `workflow_instances` | 工作流实例 | id, workflow_id, target_type, target_id, current_step, status |
| `workflow_logs` | 工作流日志 | id, instance_id, step_id, action, user_id, comment, created_at |

---

# 四、API 设计

## 4.1 API 概览

```
Base URL: /api/v1

认证方式: Bearer Token (JWT)
内容类型: application/json
文件上传: multipart/form-data
实时推送: WebSocket /api/v1/ws
```

## 4.2 接口清单

### 4.2.1 认证模块 (/api/v1/auth)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /auth/login | 用户登录 | Public |
| POST | /auth/register | 用户注册 | Public |
| POST | /auth/refresh | 刷新 Token | Authenticated |
| POST | /auth/logout | 用户登出 | Authenticated |
| POST | /auth/forgot-password | 忘记密码 | Public |
| POST | /auth/reset-password | 重置密码 | Public (带Token) |
| GET | /auth/me | 获取当前用户信息 | Authenticated |

### 4.2.2 用户模块 (/api/v1/users)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | /users | 用户列表 | admin:users:read |
| GET | /users/{id} | 用户详情 | admin:users:read |
| POST | /users | 创建用户 | admin:users:create |
| PUT | /users/{id} | 更新用户 | admin:users:update |
| DELETE | /users/{id} | 删除用户 | admin:users:delete |
| PUT | /users/{id}/roles | 分配角色 | admin:roles:assign |

### 4.2.3 翻译模块 (/api/v1/translation)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /translation/tasks | 创建翻译任务 | translation:create |
| GET | /translation/tasks | 翻译任务列表 | translation:read |
| GET | /translation/tasks/{id} | 任务详情 | translation:read |
| PUT | /translation/tasks/{id} | 更新任务 | translation:update |
| DELETE | /translation/tasks/{id} | 删除任务 | translation:delete |
| POST | /translation/tasks/{id}/execute | 执行翻译 | translation:execute |
| GET | /translation/tasks/{id}/segments | 获取翻译片段 | translation:read |
| PUT | /translation/segments/{id} | 编辑翻译片段 | translation:update |
| GET | /translation/tasks/{id}/export | 导出翻译结果 | translation:export |
| GET | /translation/memories | 翻译记忆搜索 | translation:read |
| POST | /translation/memories | 添加翻译记忆 | translation:update |
| GET | /translation/languages | 支持语言列表 | Authenticated |

### 4.2.4 比对模块 (/api/v1/compare)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /compare/tasks | 创建比对任务 | compare:create |
| GET | /compare/tasks | 比对任务列表 | compare:read |
| GET | /compare/tasks/{id} | 比对任务详情 | compare:read |
| DELETE | /compare/tasks/{id} | 删除比对任务 | compare:delete |
| POST | /compare/tasks/{id}/execute | 执行比对 | compare:execute |
| GET | /compare/tasks/{id}/pairs | 获取对齐句对 | compare:read |
| GET | /compare/tasks/{id}/issues | 获取比对问题 | compare:read |
| PUT | /compare/issues/{id} | 更新问题状态 | compare:update |
| GET | /compare/tasks/{id}/report | 生成比对报告 | compare:export |
| GET | /compare/tasks/{id}/export | 导出比对结果 | compare:export |

### 4.2.5 风险分析模块 (/api/v1/risk)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /risk/analyses | 创建风险分析 | risk:create |
| GET | /risk/analyses | 风险分析列表 | risk:read |
| GET | /risk/analyses/{id} | 风险分析详情 | risk:read |
| POST | /risk/analyses/{id}/execute | 执行风险分析 | risk:execute |
| GET | /risk/analyses/{id}/findings | 获取风险发现 | risk:read |
| PUT | /risk/findings/{id} | 更新风险发现 | risk:update |
| GET | /risk/rules | 风险规则列表 | risk:read |
| POST | /risk/rules | 创建风险规则 | risk:create |
| PUT | /risk/rules/{id} | 更新风险规则 | risk:update |
| GET | /risk/analyses/{id}/report | 生成风险报告 | risk:export |

### 4.2.6 术语库模块 (/api/v1/terminology)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /terminology/bases | 创建术语库 | terminology:create |
| GET | /terminology/bases | 术语库列表 | terminology:read |
| GET | /terminology/bases/{id} | 术语库详情 | terminology:read |
| PUT | /terminology/bases/{id} | 更新术语库 | terminology:update |
| DELETE | /terminology/bases/{id} | 删除术语库 | terminology:delete |
| GET | /terminology/bases/{id}/entries | 术语条目列表 | terminology:read |
| POST | /terminology/entries | 创建术语 | terminology:create |
| PUT | /terminology/entries/{id} | 更新术语 | terminology:update |
| DELETE | /terminology/entries/{id} | 删除术语 | terminology:delete |
| POST | /terminology/import | 批量导入术语 | terminology:create |
| GET | /terminology/export/{base_id} | 导出术语库 | terminology:export |
| GET | /terminology/search | 术语搜索 | terminology:read |
| GET | /terminology/categories | 术语分类 | terminology:read |

### 4.2.7 项目模块 (/api/v1/projects)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /projects | 创建项目 | project:create |
| GET | /projects | 项目列表 | project:read |
| GET | /projects/{id} | 项目详情 | project:read |
| PUT | /projects/{id} | 更新项目 | project:update |
| DELETE | /projects/{id} | 删除项目 | project:delete |
| POST | /projects/{id}/members | 添加成员 | project:manage |
| DELETE | /projects/{id}/members/{user_id} | 移除成员 | project:manage |
| GET | /projects/{id}/tasks | 项目任务 | project:read |
| GET | /projects/{id}/statistics | 项目统计 | project:read |
| GET | /projects/{id}/timeline | 项目时间线 | project:read |

### 4.2.8 工作流模块 (/api/v1/workflow)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /workflow/definitions | 创建工作流定义 | workflow:create |
| GET | /workflow/definitions | 工作流定义列表 | workflow:read |
| PUT | /workflow/definitions/{id} | 更新工作流定义 | workflow:update |
| POST | /workflow/instances | 启动工作流实例 | workflow:execute |
| GET | /workflow/instances | 工作流实例列表 | workflow:read |
| GET | /workflow/instances/{id} | 工作流实例详情 | workflow:read |
| POST | /workflow/instances/{id}/approve | 审批通过 | workflow:execute |
| POST | /workflow/instances/{id}/reject | 审批驳回 | workflow:execute |
| GET | /workflow/instances/{id}/logs | 工作流日志 | workflow:read |

### 4.2.9 管理模块 (/api/v1/admin)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | /admin/dashboard | 管理仪表盘 | admin:dashboard |
| GET | /admin/users | 全部用户列表 | admin:users:read |
| PUT | /admin/users/{id}/status | 用户状态管理 | admin:users:update |
| GET | /admin/roles | 角色列表 | admin:roles:read |
| POST | /admin/roles | 创建角色 | admin:roles:create |
| PUT | /admin/roles/{id} | 更新角色 | admin:roles:update |
| GET | /admin/permissions | 权限列表 | admin:roles:read |
| GET | /admin/audit-logs | 审计日志 | admin:audit:read |
| GET | /admin/statistics | 系统统计 | admin:dashboard |
| GET | /admin/settings | 系统设置 | admin:settings:read |
| PUT | /admin/settings | 更新系统设置 | admin:settings:update |

### 4.2.10 文件上传 (/api/v1/upload)

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | /upload/file | 上传文件 | Authenticated |
| POST | /upload/files | 批量上传 | Authenticated |
| GET | /upload/files/{id} | 文件信息 | Authenticated |
| GET | /upload/files/{id}/download | 下载文件 | Authenticated |
| DELETE | /upload/files/{id} | 删除文件 | Authenticated |

---

# 五、页面路由设计

## 5.1 路由表

```
/                               → 重定向到 /dashboard
/login                          → 登录页
/register                       → 注册页
/forgot-password                → 忘记密码

# 主布局（需登录）
/dashboard                      → 工作台 Dashboard

# 翻译中心
/translation                    → 翻译中心（列表）
/translation/create             → 创建翻译任务
/translation/:id                → 翻译任务详情
/translation/:id/segments       → 翻译片段编辑

# 文档比对中心
/compare                        → 比对中心（列表）
/compare/create                 → 创建比对任务
/compare/:id                    → 比对任务详情
/compare/:id/report             → 比对报告

# 术语库中心
/terminology                    → 术语库中心
/terminology/:baseId            → 术语库详情
/terminology/:baseId/entries    → 术语条目
/terminology/import             → 导入术语

# 风险分析中心
/risk                           → 风险分析中心
/risk/:id                       → 风险分析详情
/risk/:id/report                → 风险报告

# 项目管理中心
/projects                       → 项目列表
/projects/create                → 创建项目
/projects/:id                   → 项目详情
/projects/:id/tasks             → 项目任务
/projects/:id/settings          → 项目设置

# 工作流
/workflow                       → 工作流中心
/workflow/:id                   → 工作流详情

# 个人中心
/profile                        → 个人信息
/profile/settings               → 账号设置

# 管理员后台（layout: AdminLayout）
/admin                          → 管理员仪表盘
/admin/users                    → 用户管理
/admin/roles                    → 角色管理
/admin/settings                 → 系统设置
/admin/audit-logs               → 审计日志
/admin/licenses                 → 许可证管理

# 错误页
/403                            → 权限不足
/404                            → 页面不存在
/:pathMatch(.*)*                → 404
```

## 5.2 路由守卫逻辑

```
1. 全局前置守卫 (beforeEach):
   - 检查 Token 是否存在且有效
   - 未登录 → 跳转 /login
   - Token 过期 → 尝试 refresh，失败则跳转 /login

2. 权限守卫:
   - 从路由 meta.permission 获取所需权限
   - 从 Pinia store 获取用户权限列表
   - 无权限 → 跳转 /403

3. 动态路由:
   - 登录成功后根据角色动态注册路由
   - admin 角色加载 /admin/* 路由组
```

---

# 六、RBAC 权限设计

## 6.1 角色定义

### 系统预置角色

| 角色 | Code | 描述 | 级别 |
|------|------|------|------|
| 超级管理员 | super_admin | 系统全部权限，不可删除 | System |
| 组织管理员 | org_admin | 管理所属组织及下级组织 | Org |
| 高级译员 | senior_translator | 翻译、审核、术语管理 | Org |
| 译员 | translator | 翻译任务执行 | Org |
| 审核员 | reviewer | 翻译审核、质量检查 | Org |
| 项目经理 | project_manager | 项目创建与管理 | Org |
| 观察者 | viewer | 只读权限 | Org |

### 可自定义角色

组织管理员可创建自定义角色，从权限池中组合权限。

## 6.2 权限定义

权限采用 `resource:action` 格式：

```
# 翻译模块
translation:read          — 查看翻译任务
translation:create        — 创建翻译任务
translation:update        — 编辑翻译任务
translation:delete        — 删除翻译任务
translation:execute       — 执行翻译
translation:review        — 审核翻译
translation:export        — 导出翻译结果

# 比对模块
compare:read              — 查看比对任务
compare:create            — 创建比对任务
compare:execute           — 执行比对
compare:export            — 导出比对报告

# 风险分析模块
risk:read                 — 查看风险分析
risk:create               — 创建风险分析
risk:execute              — 执行风险分析
risk:export               — 导出风险报告

# 术语库模块
terminology:read          — 查看术语库
terminology:create        — 创建术语条目
terminology:update        — 编辑术语条目
terminology:delete        — 删除术语条目
terminology:import        — 批量导入术语
terminology:export        — 导出术语库

# 项目模块
project:read              — 查看项目
project:create            — 创建项目
project:update            — 编辑项目
project:delete            — 删除项目
project:manage            — 管理项目成员

# 工作流模块
workflow:read             — 查看工作流
workflow:create           — 创建工作流
workflow:update           — 更新工作流
workflow:execute          — 审批操作

# 管理模块
admin:dashboard           — 管理仪表盘
admin:users:read          — 查看用户
admin:users:create        — 创建用户
admin:users:update        — 编辑用户
admin:users:delete        — 删除用户
admin:roles:read          — 查看角色
admin:roles:create        — 创建角色
admin:roles:update        — 编辑角色
admin:roles:assign        — 分配角色
admin:audit:read          — 查看审计日志
admin:settings:read       — 查看系统设置
admin:settings:update     — 更新系统设置
```

## 6.3 角色-权限矩阵

| 权限 | super_admin | org_admin | project_manager | senior_translator | translator | reviewer | viewer |
|------|:-----------:|:---------:|:---------------:|:-----------------:|:----------:|:--------:|:------:|
| translation:read | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| translation:create | ✓ | ✓ | ✓ | ✓ | ✓ | — | — |
| translation:execute | ✓ | ✓ | — | ✓ | ✓ | — | — |
| translation:review | ✓ | ✓ | ✓ | ✓ | — | ✓ | — |
| translation:export | ✓ | ✓ | ✓ | ✓ | — | ✓ | — |
| compare:read | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| compare:create | ✓ | ✓ | ✓ | ✓ | — | ✓ | — |
| compare:execute | ✓ | ✓ | — | ✓ | — | ✓ | — |
| risk:read | ✓ | ✓ | ✓ | ✓ | — | ✓ | ✓ |
| risk:create | ✓ | ✓ | — | — | — | ✓ | — |
| terminology:read | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| terminology:create | ✓ | ✓ | ✓ | ✓ | — | — | — |
| terminology:update | ✓ | ✓ | ✓ | ✓ | — | — | — |
| project:read | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| project:create | ✓ | ✓ | ✓ | — | — | — | — |
| project:manage | ✓ | ✓ | ✓ | — | — | — | — |
| workflow:execute | ✓ | ✓ | ✓ | ✓ | — | ✓ | — |
| admin:* | ✓ | — | — | — | — | — | — |

---

# 七、微服务划分

## 7.1 服务架构图

```
                          ┌──────────────────┐
                          │   Nginx Gateway  │
                          │  (反向代理/SSL)   │
                          └────────┬─────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    │              │              │
              ┌─────▼─────┐ ┌─────▼─────┐ ┌─────▼─────┐
              │   Front   │ │ API Gateway│ │  WebSocket│
              │   (Vue3)  │ │ (FastAPI)  │ │  Server   │
              └───────────┘ └─────┬─────┘ └───────────┘
                                  │
        ┌────────────┬────────────┼────────────┬────────────┐
        │            │            │            │            │
   ┌────▼────┐ ┌────▼────┐ ┌────▼────┐ ┌────▼────┐ ┌────▼────┐
   │  Auth   │ │Translate│ │ Compare │ │  Risk   │ │  Term   │
   │ Service │ │ Service │ │ Service │ │ Service │ │ Service │
   └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘
        │            │            │            │            │
        └────────────┴────────────┴────────────┴────────────┘
                                  │
              ┌───────────────────┼───────────────────┐
              │                   │                   │
        ┌─────▼─────┐      ┌─────▼─────┐      ┌─────▼─────┐
        │ PostgreSQL │      │   Redis   │      │   MinIO   │
        │  (主库)    │      │ (缓存/队列)│      │ (文件存储) │
        └───────────┘      └───────────┘      └───────────┘
              │
        ┌─────▼─────┐      ┌───────────┐
        │   Milvus  │      │  Celery   │
        │ (向量检索) │      │(异步任务)  │
        └───────────┘      └───────────┘
```

## 7.2 服务职责划分

### 初期阶段（Monolith + 模块化）
考虑到项目初期快速迭代的需求，采用 **模块化单体架构**，通过清晰的模块边界为未来拆分做准备：

| 模块 | 职责 | 独立拆分优先级 |
|------|------|:---:|
| auth-module | 认证、授权、RBAC | P1 |
| translation-module | 文档翻译、OCR、TM管理 | P1 |
| compare-module | 文档比对、对齐、差异检测 | P2 |
| risk-module | 风险分析、规则引擎 | P2 |
| terminology-module | 术语库管理 | P3 |
| project-module | 项目管理、成员管理 | P3 |
| workflow-module | 工作流引擎、审批流程 | P3 |
| file-module | 文件上传、存储管理 | P1 |
| notification-module | 消息通知、邮件 | P3 |

### 后期演进（微服务拆分）

```
阶段一（当前）    →  阶段二（6个月后）    →  阶段三（12个月后）
Monolith          →  API Gateway          →  全微服务
+ Modular         →  + 核心服务拆分        →  + K8s 编排
                  →  + 消息队列            →  + 服务网格
```

---

## 7.3 技术栈总览

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端框架 | Vue 3.4+ | Composition API + `<script setup>` |
| 前端语言 | TypeScript 5.x | 类型安全 |
| 构建工具 | Vite 5.x | 极速开发体验 |
| UI 框架 | Element Plus 2.x | 企业级组件库 |
| 状态管理 | Pinia 2.x | Vue 官方推荐 |
| 图表库 | ECharts 5.x | 数据可视化 |
| HTTP 客户端 | Axios 1.x | 请求拦截/响应处理 |
| 后端框架 | FastAPI 0.110+ | 高性能异步框架 |
| ORM | SQLAlchemy 2.0+ | 异步支持 |
| 数据库 | PostgreSQL 16 | 主数据库 |
| 向量数据库 | Milvus 2.3+ | 语义检索/翻译记忆相似度 |
| 缓存 | Redis 7 | 会话/Session/任务队列 |
| 对象存储 | MinIO | 文件存储（兼容S3） |
| 任务队列 | Celery + Redis | 异步翻译/比对任务 |
| 数据库迁移 | Alembic | 版本化管理 |
| API 文档 | Swagger/OpenAPI | 自动生成 |
| 认证 | JWT + OAuth2 | Token 认证 |
| 容器化 | Docker + Compose | 开发/部署环境 |
| CI/CD | GitHub Actions | 自动化流水线 |

---

> **文档版本**: v1.0 | **日期**: 2026-06-04 | **作者**: LexBridge AI Team
