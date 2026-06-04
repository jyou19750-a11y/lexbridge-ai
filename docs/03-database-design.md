# LexBridge AI —— 数据库设计文档

## 数据库设计 v1.0

---

## 1. 数据库技术选型

| 组件 | 技术 | 用途 |
|------|------|------|
| 主数据库 | PostgreSQL 16 | 业务数据存储 |
| 向量数据库 | Milvus 2.3 | 翻译记忆相似检索、语义比对 |
| 缓存 | Redis 7 | Session、热点数据、任务队列 |
| 对象存储 | MinIO | 文档文件存储 |
| 搜索引擎 | PostgreSQL Full-Text | 术语搜索（初期）、未来可迁移至 Elasticsearch |

---

## 2. 核心表结构 DDL

### 2.1 用户与权限

```sql
-- 组织表
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    parent_id UUID REFERENCES organizations(id),
    type VARCHAR(20) DEFAULT 'company',  -- company, law_firm, government
    contact_email VARCHAR(255),
    contact_phone VARCHAR(50),
    address TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 用户表
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    avatar_url VARCHAR(500),
    phone VARCHAR(30),
    org_id UUID REFERENCES organizations(id),
    is_active BOOLEAN DEFAULT true,
    is_superuser BOOLEAN DEFAULT false,
    last_login_at TIMESTAMP,
    last_login_ip VARCHAR(45),
    password_changed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 角色表
CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    org_id UUID REFERENCES organizations(id),
    is_system BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 用户角色关联
CREATE TABLE user_roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role_id UUID NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    assigned_by UUID REFERENCES users(id),
    assigned_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, role_id)
);

-- 权限表
CREATE TABLE permissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    code VARCHAR(100) UNIQUE NOT NULL,  -- 如 translation:create
    resource VARCHAR(50) NOT NULL,
    action VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 角色权限关联
CREATE TABLE role_permissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role_id UUID NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    permission_id UUID NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
    UNIQUE(role_id, permission_id)
);

-- 刷新令牌
CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    revoked BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_users_org ON users(org_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_user_roles_user ON user_roles(user_id);
CREATE INDEX idx_role_permissions_role ON role_permissions(role_id);
```

### 2.2 翻译模块

```sql
-- 翻译任务
CREATE TABLE translation_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    name VARCHAR(255) NOT NULL,
    source_lang VARCHAR(10) NOT NULL,
    target_lang VARCHAR(10) NOT NULL,
    source_file_id UUID REFERENCES uploaded_files(id),
    source_text TEXT,
    source_format VARCHAR(10),  -- docx, pdf, txt
    status VARCHAR(20) DEFAULT 'pending',
    -- pending → processing → completed / failed
    -- pending → queued → processing → completed
    word_count INTEGER DEFAULT 0,
    segment_count INTEGER DEFAULT 0,
    translated_count INTEGER DEFAULT 0,
    engine_type VARCHAR(20) DEFAULT 'llm',  -- llm, tm, hybrid
    terminology_base_id UUID,
    use_tm BOOLEAN DEFAULT true,
    options JSONB DEFAULT '{}',
    translator_id UUID REFERENCES users(id),
    reviewer_id UUID REFERENCES users(id),
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_by UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 翻译片段
CREATE TABLE translation_segments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES translation_tasks(id) ON DELETE CASCADE,
    segment_index INTEGER NOT NULL,
    source_text TEXT NOT NULL,
    translated_text TEXT,
    status VARCHAR(20) DEFAULT 'pending',
    -- pending, translated, reviewed, approved
    confidence_score FLOAT,
    term_matches JSONB DEFAULT '[]',
    tm_match BOOLEAN DEFAULT false,
    tm_source TEXT,
    translator_notes TEXT,
    reviewer_notes TEXT,
    reviewed_by UUID REFERENCES users(id),
    reviewed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(task_id, segment_index)
);

-- 翻译记忆
CREATE TABLE translation_memories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_lang VARCHAR(10) NOT NULL,
    target_lang VARCHAR(10) NOT NULL,
    source_hash VARCHAR(64) NOT NULL,  -- SHA-256 of normalized source text
    source_text TEXT NOT NULL,
    target_text TEXT NOT NULL,
    domain VARCHAR(50),
    quality_score FLOAT,
    usage_count INTEGER DEFAULT 1,
    org_id UUID REFERENCES organizations(id),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 翻译术语关联
CREATE TABLE translation_glossaries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES translation_tasks(id) ON DELETE CASCADE,
    term_entry_id UUID NOT NULL REFERENCES term_entries(id) ON DELETE CASCADE,
    segment_id UUID REFERENCES translation_segments(id),
    is_applied BOOLEAN DEFAULT true,
    UNIQUE(task_id, term_entry_id, segment_id)
);

-- 索引
CREATE INDEX idx_trans_tasks_project ON translation_tasks(project_id);
CREATE INDEX idx_trans_tasks_status ON translation_tasks(status);
CREATE INDEX idx_trans_tasks_created_by ON translation_tasks(created_by);
CREATE INDEX idx_trans_segments_task ON translation_segments(task_id);
CREATE INDEX idx_tm_source_hash ON translation_memories(source_hash);
CREATE INDEX idx_tm_langs ON translation_memories(source_lang, target_lang);
```

### 2.3 比对模块

```sql
-- 比对任务
CREATE TABLE compare_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    name VARCHAR(255) NOT NULL,
    source_file_id UUID REFERENCES uploaded_files(id),
    target_file_id UUID REFERENCES uploaded_files(id),
    source_lang VARCHAR(10) NOT NULL,
    target_lang VARCHAR(10) NOT NULL,
    source_text TEXT,
    target_text TEXT,
    status VARCHAR(20) DEFAULT 'pending',
    -- pending → aligning → comparing → completed / failed
    check_items JSONB NOT NULL DEFAULT '[
        "semantic_similarity",
        "term_consistency",
        "omission",
        "addition",
        "liability_change",
        "amount_change",
        "date_change",
        "legal_effect_change"
    ]',
    similarity_threshold FLOAT DEFAULT 0.85,
    total_pairs INTEGER DEFAULT 0,
    matched_pairs INTEGER DEFAULT 0,
    issues_found INTEGER DEFAULT 0,
    issues_resolved INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_by UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 对齐句对
CREATE TABLE alignment_pairs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES compare_tasks(id) ON DELETE CASCADE,
    pair_index INTEGER NOT NULL,
    source_segment TEXT NOT NULL,
    target_segment TEXT NOT NULL,
    source_position JSONB,  -- {start: 0, end: 150} 在原文字符位置
    target_position JSONB,
    similarity_score FLOAT,
    alignment_type VARCHAR(20) DEFAULT 'auto',
    -- auto, manual, 1-1, 1-N, N-1, N-M
    is_reviewed BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(task_id, pair_index)
);

-- 比对问题
CREATE TABLE compare_issues (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES compare_tasks(id) ON DELETE CASCADE,
    pair_id UUID REFERENCES alignment_pairs(id) ON DELETE CASCADE,
    issue_type VARCHAR(50) NOT NULL,
    -- semantic_deviation, term_inconsistency, omission, addition,
    -- liability_change, amount_change, date_change, legal_effect_change
    severity VARCHAR(20) NOT NULL,
    -- critical, high, medium, low
    source_text TEXT NOT NULL,
    target_text TEXT NOT NULL,
    description TEXT,
    suggestion TEXT,
    position JSONB,  -- 差异位置标注
    status VARCHAR(20) DEFAULT 'open',
    -- open, acknowledged, resolved, dismissed
    resolved_by UUID REFERENCES users(id),
    resolved_at TIMESTAMP,
    resolution_note TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 比对报告
CREATE TABLE compare_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES compare_tasks(id) ON DELETE CASCADE,
    format VARCHAR(10) DEFAULT 'html',
    report_data JSONB NOT NULL,
    file_url VARCHAR(500),
    generated_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_compare_tasks_project ON compare_tasks(project_id);
CREATE INDEX idx_compare_tasks_status ON compare_tasks(status);
CREATE INDEX idx_alignment_pairs_task ON alignment_pairs(task_id);
CREATE INDEX idx_compare_issues_task ON compare_issues(task_id);
CREATE INDEX idx_compare_issues_type ON compare_issues(issue_type);
CREATE INDEX idx_compare_issues_severity ON compare_issues(severity);
```

### 2.4 风险分析模块

```sql
-- 风险规则
CREATE TABLE risk_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    category VARCHAR(50) NOT NULL,
    -- liability, amount, date, legal_effect, terminology, structure
    description TEXT,
    pattern TEXT,  -- 正则或规则描述
    severity VARCHAR(20) DEFAULT 'medium',
    is_active BOOLEAN DEFAULT true,
    is_system BOOLEAN DEFAULT true,
    org_id UUID REFERENCES organizations(id),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 风险分析
CREATE TABLE risk_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    compare_task_id UUID REFERENCES compare_tasks(id) ON DELETE SET NULL,
    name VARCHAR(255) NOT NULL,
    source_file_id UUID REFERENCES uploaded_files(id),
    target_file_id UUID REFERENCES uploaded_files(id),
    source_lang VARCHAR(10) NOT NULL,
    target_lang VARCHAR(10) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    risk_score FLOAT,
    risk_level VARCHAR(20),
    -- low, medium, high, critical
    findings_count INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_by UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 风险发现
CREATE TABLE risk_findings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id UUID NOT NULL REFERENCES risk_analyses(id) ON DELETE CASCADE,
    rule_id UUID REFERENCES risk_rules(id),
    category VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    source_text TEXT NOT NULL,
    target_text TEXT NOT NULL,
    description TEXT,
    legal_impact TEXT,
    suggestion TEXT,
    confidence FLOAT DEFAULT 0.8,
    status VARCHAR(20) DEFAULT 'open',
    -- open, reviewed, accepted, dismissed
    reviewed_by UUID REFERENCES users(id),
    reviewed_at TIMESTAMP,
    review_note TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_risk_analyses_project ON risk_analyses(project_id);
CREATE INDEX idx_risk_findings_analysis ON risk_findings(analysis_id);
CREATE INDEX idx_risk_findings_category ON risk_findings(category);
```

### 2.5 术语库模块

```sql
-- 术语库
CREATE TABLE terminology_bases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    source_lang VARCHAR(10) NOT NULL,
    target_langs JSONB NOT NULL,
    owner_id UUID NOT NULL REFERENCES users(id),
    org_id UUID REFERENCES organizations(id),
    is_public BOOLEAN DEFAULT false,
    entry_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 术语分类
CREATE TABLE term_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    base_id UUID NOT NULL REFERENCES terminology_bases(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    parent_id UUID REFERENCES term_categories(id),
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 术语条目
CREATE TABLE term_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    base_id UUID NOT NULL REFERENCES terminology_bases(id) ON DELETE CASCADE,
    category_id UUID REFERENCES term_categories(id) ON DELETE SET NULL,
    source_term VARCHAR(500) NOT NULL,
    source_term_normalized VARCHAR(500) NOT NULL,
    target_terms JSONB NOT NULL DEFAULT '{}',
    -- {"en-US": "Force Majeure", "ja-JP": "不可抗力"}
    definition TEXT,
    domain VARCHAR(100),
    -- 合同法, 公司法, 知识产权, etc.
    examples JSONB DEFAULT '[]',
    notes TEXT,
    tags JSONB DEFAULT '[]',
    status VARCHAR(20) DEFAULT 'approved',
    -- draft, pending, approved, deprecated
    version INTEGER DEFAULT 1,
    created_by UUID REFERENCES users(id),
    updated_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_term_entries_base ON term_entries(base_id);
CREATE INDEX idx_term_entries_category ON term_entries(category_id);
CREATE INDEX idx_term_entries_source ON term_entries(source_term_normalized);
CREATE INDEX idx_term_entries_domain ON term_entries(domain);
CREATE INDEX idx_term_entries_status ON term_entries(status);
```

### 2.6 项目管理模块

```sql
-- 项目
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    owner_id UUID NOT NULL REFERENCES users(id),
    org_id UUID REFERENCES organizations(id),
    source_lang VARCHAR(10) NOT NULL,
    target_lang VARCHAR(10) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    -- draft, active, paused, completed, archived
    deadline TIMESTAMP,
    terminology_base_ids UUID[] DEFAULT '{}',
    workflow_id UUID,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 项目成员
CREATE TABLE project_members (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,
    -- project_manager, translator, reviewer, observer
    joined_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(project_id, user_id)
);

-- 项目活动日志
CREATE TABLE project_activities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id),
    action VARCHAR(50) NOT NULL,
    target_type VARCHAR(50),
    target_id UUID,
    details JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_projects_owner ON projects(owner_id);
CREATE INDEX idx_projects_status ON projects(status);
CREATE INDEX idx_project_members_project ON project_members(project_id);
```

### 2.7 工作流模块

```sql
-- 工作流定义
CREATE TABLE workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    description TEXT,
    org_id UUID REFERENCES organizations(id),
    steps JSONB NOT NULL DEFAULT '[]',
    is_active BOOLEAN DEFAULT true,
    is_system BOOLEAN DEFAULT false,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 工作流实例
CREATE TABLE workflow_instances (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID NOT NULL REFERENCES workflows(id),
    target_type VARCHAR(50) NOT NULL,
    -- translation_task, compare_task, project
    target_id UUID NOT NULL,
    current_step INTEGER DEFAULT 0,
    total_steps INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'active',
    -- active, completed, rejected, cancelled
    assigned_to UUID REFERENCES users(id),
    started_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 工作流日志
CREATE TABLE workflow_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    instance_id UUID NOT NULL REFERENCES workflow_instances(id) ON DELETE CASCADE,
    step_index INTEGER NOT NULL,
    step_name VARCHAR(100),
    action VARCHAR(50) NOT NULL,
    -- start, approve, reject, reassign, comment
    user_id UUID NOT NULL REFERENCES users(id),
    comment TEXT,
    rating INTEGER,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_wf_instances_status ON workflow_instances(status);
CREATE INDEX idx_wf_instances_target ON workflow_instances(target_type, target_id);
CREATE INDEX idx_wf_logs_instance ON workflow_logs(instance_id);
```

### 2.8 文件与审计模块

```sql
-- 上传文件
CREATE TABLE uploaded_files (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    original_name VARCHAR(500) NOT NULL,
    storage_path VARCHAR(500) NOT NULL,
    storage_type VARCHAR(20) DEFAULT 'minio',
    mime_type VARCHAR(100),
    file_size BIGINT,
    file_hash VARCHAR(64),
    -- SHA-256
    uploaded_by UUID NOT NULL REFERENCES users(id),
    is_public BOOLEAN DEFAULT false,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

-- 审计日志
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    username VARCHAR(50),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50),
    resource_id UUID,
    ip_address VARCHAR(45),
    user_agent TEXT,
    details JSONB DEFAULT '{}',
    status VARCHAR(20),
    -- success, failure
    created_at TIMESTAMP DEFAULT NOW()
);

-- 系统设置
CREATE TABLE system_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    key VARCHAR(100) UNIQUE NOT NULL,
    value JSONB NOT NULL,
    description TEXT,
    updated_by UUID REFERENCES users(id),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_files_uploaded_by ON uploaded_files(uploaded_by);
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_created ON audit_logs(created_at);
CREATE INDEX idx_audit_logs_resource ON audit_logs(resource_type, resource_id);
```

---

## 3. Milvus 向量集合设计

### 3.1 translation_memory_vectors

用于翻译记忆的语义相似度检索。

```python
COLLECTION_SCHEMA = {
    "collection_name": "translation_memory_vectors",
    "dimension": 1536,  # OpenAI text-embedding-3-small
    "metric_type": "COSINE",
    "fields": [
        {"name": "id", "dtype": "INT64", "is_primary": True, "auto_id": True},
        {"name": "tm_id", "dtype": "VARCHAR", "max_length": 36},  # 关联 PostgreSQL TM ID
        {"name": "source_lang", "dtype": "VARCHAR", "max_length": 10},
        {"name": "target_lang", "dtype": "VARCHAR", "max_length": 10},
        {"name": "source_text", "dtype": "VARCHAR", "max_length": 5000},
        {"name": "domain", "dtype": "VARCHAR", "max_length": 50},
        {"name": "embedding", "dtype": "FLOAT_VECTOR", "dim": 1536}
    ],
    "index_params": {
        "index_type": "IVF_FLAT",
        "metric_type": "COSINE",
        "params": {"nlist": 1024}
    }
}
```

### 3.2 document_segment_vectors

用于文档比对时的语义相似度计算。

```python
COLLECTION_SCHEMA = {
    "collection_name": "document_segment_vectors",
    "dimension": 1536,
    "metric_type": "COSINE",
    "fields": [
        {"name": "id", "dtype": "INT64", "is_primary": True, "auto_id": True},
        {"name": "segment_id", "dtype": "VARCHAR", "max_length": 36},
        {"name": "task_id", "dtype": "VARCHAR", "max_length": 36},
        {"name": "side", "dtype": "VARCHAR", "max_length": 10},  # source / target
        {"name": "text", "dtype": "VARCHAR", "max_length": 5000},
        {"name": "lang", "dtype": "VARCHAR", "max_length": 10},
        {"name": "embedding", "dtype": "FLOAT_VECTOR", "dim": 1536}
    ],
    "index_params": {
        "index_type": "IVF_FLAT",
        "metric_type": "COSINE",
        "params": {"nlist": 1024}
    }
}
```

---

## 4. Redis 缓存设计

### 4.1 键值规范

| Key Pattern | 类型 | TTL | 说明 |
|-------------|------|-----|------|
| `session:{user_id}` | Hash | 24h | 用户会话信息 |
| `token:blacklist:{jti}` | String | Token过期时间 | JWT 黑名单 |
| `rate_limit:{user_id}:{endpoint}` | String | 窗口时间 | API 限流 |
| `cache:user:{user_id}` | String | 1h | 用户信息缓存 |
| `cache:term:{base_id}:{term}` | String | 30min | 术语缓存 |
| `cache:tm:{hash}` | String | 1h | 翻译记忆缓存 |
| `task:progress:{task_id}` | Hash | 任务完成 | 任务进度 |
| `lock:task:{task_id}` | String | 5min | 任务分布式锁 |
| `ws:connections:{user_id}` | Set | 连接期间 | WebSocket 连接 |
| `queue:translate` | List | — | 翻译任务队列 |
| `queue:compare` | List | — | 比对任务队列 |
| `queue:risk` | List | — | 风险分析任务队列 |

---

> **文档版本**: v1.0 | **日期**: 2026-06-04
