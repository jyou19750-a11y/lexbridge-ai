# LexBridge AI —— API 接口详细设计

## API 设计 v1.0

---

## 1. 通用规范

### 1.1 统一响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "request_id": "uuid-v4"
}
```

### 1.2 分页响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "pages": 5
  }
}
```

### 1.3 错误码定义

| 状态码 | code | 说明 |
|--------|------|------|
| 400 | 40001 | 参数校验失败 |
| 401 | 40101 | Token 无效或过期 |
| 401 | 40102 | 用户名或密码错误 |
| 403 | 40301 | 无访问权限 |
| 404 | 40401 | 资源不存在 |
| 409 | 40901 | 资源冲突（重复） |
| 413 | 41301 | 文件大小超限 |
| 415 | 41501 | 不支持的文件格式 |
| 422 | 42201 | 业务逻辑校验失败 |
| 429 | 42901 | 请求频率超限 |
| 500 | 50001 | 服务器内部错误 |
| 503 | 50301 | 服务暂不可用（AI模型繁忙） |

---

## 2. 认证接口

### 2.1 POST /api/v1/auth/login

**请求体:**
```json
{
  "username": "string",
  "password": "string",
  "remember_me": false
}
```

**响应:**
```json
{
  "code": 200,
  "data": {
    "access_token": "eyJ...",
    "refresh_token": "eyJ...",
    "token_type": "bearer",
    "expires_in": 3600,
    "user": {
      "id": "uuid",
      "username": "string",
      "email": "string",
      "full_name": "string",
      "roles": ["translator"],
      "permissions": ["translation:read", "translation:create"]
    }
  }
}
```

### 2.2 POST /api/v1/auth/register

**请求体:**
```json
{
  "username": "string (3-50 chars)",
  "email": "string (valid email)",
  "password": "string (8-128 chars, 至少1大写1数字1特殊字符)",
  "full_name": "string",
  "organization": "string (optional)"
}
```

### 2.3 POST /api/v1/auth/refresh

**请求体:**
```json
{
  "refresh_token": "string"
}
```

---

## 3. 翻译接口

### 3.1 POST /api/v1/translation/tasks

创建翻译任务。

**请求体:**
```json
{
  "project_id": "uuid (optional)",
  "name": "string (required)",
  "source_lang": "zh-CN",
  "target_lang": "en-US",
  "source_file_id": "uuid (required)",
  "terminology_base_id": "uuid (optional)",
  "use_tm": true,
  "engine_type": "llm",
  "options": {
    "preserve_formatting": true,
    "formal_style": true,
    "glossary_priority": "high"
  }
}
```

**响应:**
```json
{
  "code": 200,
  "data": {
    "id": "uuid",
    "name": "合同翻译-中译英",
    "source_lang": "zh-CN",
    "target_lang": "en-US",
    "status": "pending",
    "word_count": 15230,
    "estimated_time": 120,
    "created_at": "2026-06-04T10:30:00Z"
  }
}
```

### 3.2 POST /api/v1/translation/tasks/{id}/execute

**请求体:**
```json
{
  "force_retranslate": false
}
```

**响应 (SSE 流式):**
```
event: progress
data: {"stage":"ocr","progress":30,"message":"正在解析文档..."}

event: progress
data: {"stage":"segment","progress":50,"message":"正在切分文本段落..."}

event: progress
data: {"stage":"translate","progress":70,"segment_index":42,"total_segments":120}

event: segment
data: {"index":42,"source":"甲方应于...","target":"Party A shall...","confidence":0.95}

event: complete
data: {"task_id":"uuid","status":"completed","duration":85.3}
```

### 3.3 GET /api/v1/translation/tasks/{id}/segments

**查询参数:**
- `page` (int, default 1)
- `page_size` (int, default 50)
- `status` (string, optional): pending/translated/reviewed
- `search` (string, optional): 搜索原文或译文关键词

**响应:**
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": "uuid",
        "index": 1,
        "source_text": "本合同由以下双方于2024年1月1日签订：",
        "translated_text": "This Agreement is entered into as of January 1, 2024 by and between:",
        "status": "translated",
        "confidence_score": 0.98,
        "term_matches": [
          {"term": "合同", "translation": "Agreement", "position": [0, 2]}
        ],
        "reviewer_notes": null,
        "updated_at": "2026-06-04T10:32:00Z"
      }
    ],
    "total": 120,
    "page": 1,
    "page_size": 50
  }
}
```

### 3.4 PUT /api/v1/translation/segments/{id}

**请求体:**
```json
{
  "translated_text": "修改后的译文",
  "status": "reviewed",
  "reviewer_notes": "注意法律术语的规范性"
}
```

---

## 4. 比对接口

### 4.1 POST /api/v1/compare/tasks

**请求体:**
```json
{
  "project_id": "uuid (optional)",
  "name": "string (required)",
  "source_file_id": "uuid (required)",
  "target_file_id": "uuid (required)",
  "source_lang": "zh-CN",
  "target_lang": "en-US",
  "check_items": [
    "semantic_similarity",
    "term_consistency",
    "omission",
    "addition",
    "liability_change",
    "amount_change",
    "date_change",
    "legal_effect_change"
  ],
  "similarity_threshold": 0.85
}
```

### 4.2 POST /api/v1/compare/tasks/{id}/execute

**响应 (SSE 流式):**
```
event: progress
data: {"stage":"alignment","progress":25,"message":"正在逐句对齐..."}

event: progress
data: {"stage":"compare","progress":50,"message":"正在比对..."}

event: issue
data: {"type":"omission","severity":"high","source":"甲方应承担全部违约责任","target":"Party A shall bear the liability","description":"漏译：'全部'和'违约'未完整翻译"}

event: complete
data: {"task_id":"uuid","total_pairs":120,"issues_found":15}
```

### 4.3 GET /api/v1/compare/tasks/{id}/issues

**响应:**
```json
{
  "code": 200,
  "data": {
    "summary": {
      "total_issues": 15,
      "critical": 2,
      "high": 5,
      "medium": 6,
      "low": 2,
      "by_type": {
        "semantic_deviation": 3,
        "term_inconsistency": 4,
        "omission": 2,
        "addition": 1,
        "liability_change": 1,
        "amount_change": 2,
        "date_change": 1,
        "legal_effect_change": 1
      }
    },
    "items": [
      {
        "id": "uuid",
        "type": "amount_change",
        "severity": "critical",
        "source_segment": "违约金为合同总金额的30%",
        "target_segment": "The liquidated damages shall be 20% of the total contract amount",
        "description": "金额不一致：原文30%，译文20%",
        "suggestion": "建议修改为 '30% of the total contract amount'",
        "position": {"source_start": 15, "source_end": 17, "target_start": 42, "target_end": 44},
        "status": "open"
      }
    ]
  }
}
```

### 4.4 GET /api/v1/compare/tasks/{id}/report

生成完整的比对报告（HTML/PDF）。

**查询参数:**
- `format` (string): html / pdf / docx
- `language` (string): zh-CN / en-US

---

## 5. 风险分析接口

### 5.1 POST /api/v1/risk/analyses

**请求体:**
```json
{
  "project_id": "uuid (optional)",
  "compare_task_id": "uuid (optional)",
  "source_file_id": "uuid",
  "target_file_id": "uuid",
  "source_lang": "zh-CN",
  "target_lang": "en-US",
  "risk_rules": ["all"],
  "custom_rules": [
    {
      "name": "自定义规则",
      "pattern": "regex_pattern",
      "severity": "high"
    }
  ]
}
```

### 5.2 GET /api/v1/risk/analyses/{id}/findings

**响应:**
```json
{
  "code": 200,
  "data": {
    "risk_score": 72.5,
    "risk_level": "high",
    "findings": [
      {
        "id": "uuid",
        "rule_name": "责任主体变化检测",
        "category": "liability",
        "severity": "critical",
        "source_text": "甲方应承担全部责任",
        "target_text": "Both parties shall bear joint liability",
        "description": "责任主体从单方(甲方)变为双方(Both parties)，法律效力发生重大变化",
        "legal_impact": "可能导致责任划分争议",
        "suggestion": "确认责任分配是否符合合同原意",
        "confidence": 0.95
      }
    ],
    "category_breakdown": {
      "liability": {"count": 3, "score": 85},
      "amount": {"count": 2, "score": 90},
      "date": {"count": 1, "score": 60},
      "legal_effect": {"count": 2, "score": 75}
    }
  }
}
```

---

## 6. 术语库接口

### 6.1 POST /api/v1/terminology/bases

**请求体:**
```json
{
  "name": "中国合同法术语库",
  "description": "包含中国合同法常用法律术语的中英对照",
  "source_lang": "zh-CN",
  "target_langs": ["en-US", "ja-JP"],
  "is_public": false
}
```

### 6.2 POST /api/v1/terminology/entries

**请求体:**
```json
{
  "base_id": "uuid",
  "category_id": "uuid (optional)",
  "source_term": "不可抗力",
  "target_terms": {
    "en-US": "Force Majeure",
    "ja-JP": "不可抗力（ふかこうりょく）"
  },
  "definition": "指不能预见、不能避免并不能克服的客观情况",
  "domain": "合同法",
  "examples": [
    {
      "source": "因不可抗力导致合同无法履行的，不承担违约责任",
      "target": "If the contract cannot be performed due to force majeure, no liability for breach of contract shall be borne"
    }
  ],
  "notes": "注意与'意外事件'的区别"
}
```

### 6.3 POST /api/v1/terminology/import

**请求体:** `multipart/form-data`
- `file`: Excel/CSV/TBX 文件
- `base_id`: 目标术语库
- `mode`: append / replace

### 6.4 GET /api/v1/terminology/search

**查询参数:**
- `q` (string): 搜索关键词
- `base_id` (uuid, optional): 限定术语库
- `source_lang` (string): 源语言
- `target_lang` (string): 目标语言
- `domain` (string, optional): 领域筛选
- `page`, `page_size`

---

## 7. 项目接口

### 7.1 POST /api/v1/projects

**请求体:**
```json
{
  "name": "中美合资企业合同翻译项目",
  "description": "翻译并审核中美合资企业设立相关法律文件",
  "source_lang": "zh-CN",
  "target_lang": "en-US",
  "deadline": "2026-07-15T23:59:59Z",
  "members": [
    {"user_id": "uuid1", "role": "project_manager"},
    {"user_id": "uuid2", "role": "translator"},
    {"user_id": "uuid3", "role": "reviewer"}
  ],
  "terminology_base_ids": ["uuid"],
  "workflow_id": "uuid (optional)"
}
```

### 7.2 GET /api/v1/projects/{id}/statistics

**响应:**
```json
{
  "code": 200,
  "data": {
    "total_translation_tasks": 15,
    "completed_translations": 10,
    "in_progress_translations": 3,
    "pending_translations": 2,
    "total_words": 125000,
    "translated_words": 89000,
    "total_compare_tasks": 8,
    "completed_compares": 5,
    "issues_found": 45,
    "issues_resolved": 30,
    "risk_analyses": 3,
    "team_members": 12,
    "progress_percentage": 68.5
  }
}
```

---

## 8. 工作流接口

### 8.1 POST /api/v1/workflow/definitions

**请求体:**
```json
{
  "name": "标准翻译审核流程",
  "description": "翻译→自检→一审→二审→终审",
  "steps": [
    {
      "order": 1,
      "name": "翻译",
      "assignee_role": "translator",
      "action": "translate",
      "timeout_hours": 48
    },
    {
      "order": 2,
      "name": "自检",
      "assignee_role": "translator",
      "action": "self_review",
      "timeout_hours": 4
    },
    {
      "order": 3,
      "name": "一审",
      "assignee_role": "reviewer",
      "action": "review",
      "timeout_hours": 24
    },
    {
      "order": 4,
      "name": "二审",
      "assignee_role": "reviewer",
      "action": "final_review",
      "timeout_hours": 24
    },
    {
      "order": 5,
      "name": "终审",
      "assignee_role": "senior_translator",
      "action": "approve",
      "timeout_hours": 12
    }
  ]
}
```

### 8.2 POST /api/v1/workflow/instances/{id}/approve

**请求体:**
```json
{
  "comment": "译文质量良好，术语使用准确，同意通过",
  "rating": 4
}
```

### 8.3 POST /api/v1/workflow/instances/{id}/reject

**请求体:**
```json
{
  "comment": "第3-5段法律术语使用不规范，请参考术语库修订",
  "revision_required": true,
  "reject_reasons": ["term_inconsistency", "translation_quality"]
}
```

---

## 9. 管理接口

### 9.1 GET /api/v1/admin/dashboard

**响应:**
```json
{
  "code": 200,
  "data": {
    "users": {"total": 156, "active": 142, "new_today": 3},
    "projects": {"total": 45, "active": 12, "completed_this_month": 8},
    "translations": {
      "total_words": 2580000,
      "this_month_words": 320000,
      "avg_quality_score": 92.5
    },
    "system_health": {
      "cpu_usage": 45.2,
      "memory_usage": 62.8,
      "disk_usage": 38.5,
      "api_latency_p99": 320
    },
    "usage_trend": [
      {"date": "2026-06-01", "translations": 25, "comparisons": 12},
      {"date": "2026-06-02", "translations": 30, "comparisons": 15}
    ]
  }
}
```

---

## 10. WebSocket 实时推送

### 连接

```
ws://host:port/api/v1/ws?token={jwt_token}
```

### 事件类型

| 事件 | 说明 |
|------|------|
| `translation.progress` | 翻译进度更新 |
| `compare.progress` | 比对进度更新 |
| `workflow.notification` | 工作流审批通知 |
| `project.update` | 项目状态变更 |
| `system.notification` | 系统通知 |

### 消息格式

```json
{
  "type": "translation.progress",
  "data": {
    "task_id": "uuid",
    "stage": "translating",
    "progress": 65,
    "message": "正在翻译第 78/120 段..."
  },
  "timestamp": "2026-06-04T10:35:00Z"
}
```

---

> **文档版本**: v1.0 | **日期**: 2026-06-04
