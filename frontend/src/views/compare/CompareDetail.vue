<template>
  <div class="compare-detail">
    <div class="page-header">
      <el-page-header @back="$router.back()" :content="task?.name || '比对详情'" />
    </div>

    <!-- Summary -->
    <el-row v-if="summary" :gutter="16" style="margin-top: 16px">
      <el-col :span="6" v-for="s in summaryCards" :key="s.label">
        <el-card shadow="never" class="text-center">
          <div :style="{ fontSize: '28px', fontWeight: 700, color: s.color }">{{ s.value }}</div>
          <div class="text-secondary" style="font-size: 13px">{{ s.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Issues List -->
    <el-card shadow="never" style="margin-top: 16px">
      <template #header>
        <div class="flex-between">
          <span class="card-title">发现问题 ({{ issues.length }})</span>
          <div>
            <el-select v-model="issueFilter" size="small" style="width: 120px; margin-right: 8px" placeholder="严重程度">
              <el-option label="全部" value="" />
              <el-option label="严重" value="critical" />
              <el-option label="高" value="high" />
              <el-option label="中" value="medium" />
              <el-option label="低" value="low" />
            </el-select>
            <el-select v-model="typeFilter" size="small" style="width: 140px" placeholder="问题类型">
              <el-option label="全部" value="" />
              <el-option v-for="t in issueTypes" :key="t.value" :label="t.label" :value="t.value" />
            </el-select>
          </div>
        </div>
      </template>

      <div v-for="issue in filteredIssues" :key="issue.id" class="issue-card">
        <div class="issue-header">
          <div class="flex-start" style="gap: 8px">
            <el-tag :type="sevTag(issue.severity)" size="small" effect="dark">{{ sevLabel(issue.severity) }}</el-tag>
            <el-tag type="info" size="small">{{ typeLabel(issue.issue_type) }}</el-tag>
            <el-tag v-if="issue.status === 'open'" size="small" type="warning">待处理</el-tag>
            <el-tag v-else-if="issue.status === 'resolved'" size="small" type="success">已解决</el-tag>
          </div>
          <div>
            <el-button v-if="issue.status === 'open'" text type="primary" size="small" @click="resolveIssue(issue)">标记已解决</el-button>
            <el-button v-if="issue.status === 'open'" text type="danger" size="small" @click="dismissIssue(issue)">忽略</el-button>
          </div>
        </div>

        <div class="issue-content">
          <div class="issue-text-pair">
            <div class="text-block source">
              <div class="text-label">原文:</div>
              <div class="text-value">{{ issue.source_text }}</div>
            </div>
            <div class="text-block target">
              <div class="text-label">译文:</div>
              <div class="text-value" :class="{ 'has-issue': issue.issue_type !== 'omission' }">{{ issue.target_text }}</div>
            </div>
          </div>
          <div class="issue-desc">
            <el-icon><WarningFilled /></el-icon>
            <span>{{ issue.description }}</span>
          </div>
          <div v-if="issue.suggestion" class="issue-suggestion">
            <el-icon><Opportunity /></el-icon>
            <span>建议: {{ issue.suggestion }}</span>
          </div>
        </div>
      </div>

      <el-empty v-if="filteredIssues.length === 0" description="暂无问题" />
    </el-card>

    <!-- Alignment Pairs (for viewing aligned segments) -->
    <el-card shadow="never" style="margin-top: 16px">
      <template #header>
        <span class="card-title">逐句对齐 ({{ pairs.length }} 对)</span>
      </template>
      <el-table :data="pairs" size="small" max-height="400">
        <el-table-column type="index" width="50" />
        <el-table-column prop="source_segment" label="原文" min-width="300" show-overflow-tooltip />
        <el-table-column prop="target_segment" label="译文" min-width="300" show-overflow-tooltip />
        <el-table-column label="相似度" width="100">
          <template #default="{ row }">
            <el-progress :percentage="Math.round(row.similarity_score * 100)" :status="row.similarity_score < 0.85 ? 'exception' : 'success'" />
          </template>
        </el-table-column>
        <el-table-column label="对齐类型" width="100">
          <template #default="{ row }">{{ row.alignment_type }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { compareApi } from '@/api/compare'
import { ElMessage } from 'element-plus'

const route = useRoute()
const taskId = route.params.id as string

const task = ref<any>(null)
const pairs = ref<any[]>([])
const issues = ref<any[]>([])
const summary = ref<any>(null)
const issueFilter = ref('')
const typeFilter = ref('')

const issueTypes = [
  { value: 'semantic_deviation', label: '语义偏差' },
  { value: 'term_inconsistency', label: '术语不一致' },
  { value: 'omission', label: '漏译' },
  { value: 'addition', label: '增译' },
  { value: 'liability_change', label: '责任变化' },
  { value: 'amount_change', label: '金额变化' },
  { value: 'date_change', label: '日期变化' },
  { value: 'legal_effect_change', label: '效力变化' }
]

const summaryCards = computed(() => {
  if (!summary.value) return []
  return [
    { label: '总问题数', value: summary.value.total_issues, color: '#ef4444' },
    { label: '严重', value: summary.value.critical, color: '#dc2626' },
    { label: '高', value: summary.value.high, color: '#f59e0b' },
    { label: '中/低', value: (summary.value.medium || 0) + (summary.value.low || 0), color: '#6366f1' }
  ]
})

const filteredIssues = computed(() => {
  let result = issues.value
  if (issueFilter.value) result = result.filter(i => i.severity === issueFilter.value)
  if (typeFilter.value) result = result.filter(i => i.issue_type === typeFilter.value)
  return result
})

function sevTag(s: string) {
  const m: Record<string, string> = { critical: 'danger', high: 'warning', medium: '', low: 'info' }
  return m[s] || 'info'
}
function sevLabel(s: string) {
  const m: Record<string, string> = { critical: '严重', high: '高', medium: '中', low: '低' }
  return m[s] || s
}
function typeLabel(t: string) {
  return issueTypes.find(i => i.value === t)?.label || t
}

async function loadData() {
  try {
    const [taskRes, pairsRes, issuesRes] = await Promise.all([
      compareApi.getTask(taskId),
      compareApi.getPairs(taskId, { page_size: 100 }),
      compareApi.getIssues(taskId)
    ])
    task.value = taskRes.data
    pairs.value = pairsRes.data.items
    issues.value = issuesRes.data.items
    summary.value = issuesRes.data.summary
  } catch {
    // Demo data
    task.value = { id: taskId, name: '合同翻译比对-中英', status: 'completed', source_lang: 'zh-CN', target_lang: 'en-US' }
    pairs.value = [
      { id: 'p1', task_id: taskId, pair_index: 1, source_segment: '本合同由以下双方于2024年1月1日签订：', target_segment: 'This Agreement is entered into as of January 1, 2024 by and between:', similarity_score: 0.98, alignment_type: '1-1', is_reviewed: true },
      { id: 'p2', task_id: taskId, pair_index: 2, source_segment: '违约金为合同总金额的30%', target_segment: 'The liquidated damages shall be 20% of the total contract amount', similarity_score: 0.72, alignment_type: '1-1', is_reviewed: false },
      { id: 'p3', task_id: taskId, pair_index: 3, source_segment: '甲方应承担全部违约责任', target_segment: 'Party A shall bear the liability', similarity_score: 0.65, alignment_type: '1-1', is_reviewed: false }
    ]
    summary.value = { total_issues: 15, critical: 2, high: 5, medium: 6, low: 2 }
    issues.value = [
      { id: 'i1', task_id: taskId, issue_type: 'amount_change', severity: 'critical', source_text: '违约金为合同总金额的30%', target_text: 'The liquidated damages shall be 20% of the total contract amount', description: '金额不一致：原文30%，译文20%', suggestion: '建议修改为 30%', status: 'open', pair_id: 'p2' },
      { id: 'i2', task_id: taskId, issue_type: 'omission', severity: 'high', source_text: '甲方应承担全部违约责任', target_text: 'Party A shall bear the liability', description: '漏译："全部"和"违约"未完整翻译', suggestion: '补充 full breach of contract liability', status: 'open', pair_id: 'p3' },
      { id: 'i3', task_id: taskId, issue_type: 'term_inconsistency', severity: 'medium', source_text: '不可抗力', target_text: 'Act of God', description: '术语翻译偏差：法律文书中建议使用 Force Majeure', suggestion: '替换为 Force Majeure', status: 'open' },
      { id: 'i4', task_id: taskId, issue_type: 'legal_effect_change', severity: 'critical', source_text: '本协议适用中华人民共和国法律', target_text: 'This Agreement shall be governed by the laws of China', description: '应使用完整表述 PRC，避免歧义', suggestion: '改为 the laws of the People\'s Republic of China', status: 'open' },
      { id: 'i5', task_id: taskId, issue_type: 'date_change', severity: 'high', source_text: '应于2024年12月31日前完成', target_text: 'shall be completed by December 31, 2025', description: '日期不一致：原文2024年，译文2025年', status: 'open' }
    ]
  }
}

async function resolveIssue(issue: any) {
  try {
    await compareApi.updateIssue(issue.id, { status: 'resolved' })
    issue.status = 'resolved'
    ElMessage.success('已标记为已解决')
  } catch { issue.status = 'resolved' }
}

async function dismissIssue(issue: any) {
  try {
    await compareApi.updateIssue(issue.id, { status: 'dismissed' })
    issue.status = 'dismissed'
    ElMessage.success('已忽略')
  } catch { issue.status = 'dismissed' }
}

onMounted(loadData)
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; }
.text-center { text-align: center; }

.issue-card {
  border: 1px solid var(--lex-border);
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;

  .issue-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
  }

  .issue-text-pair {
    display: flex;
    gap: 16px;
    margin-bottom: 12px;

    .text-block {
      flex: 1;
      padding: 10px;
      background: var(--lex-bg);
      border-radius: 6px;
      &.source { border-left: 3px solid #6366f1; }
      &.target { border-left: 3px solid #ef4444; }
      .text-label { font-size: 12px; color: var(--lex-text-secondary); margin-bottom: 4px; font-weight: 500 }
      .text-value { font-size: 14px; line-height: 1.6; }
      .has-issue { color: #ef4444; }
    }
  }

  .issue-desc {
    display: flex; align-items: flex-start; gap: 6px;
    padding: 8px 12px; background: #fff3cd; border-radius: 6px;
    font-size: 13px; color: #856404; margin-bottom: 8px;
  }

  .issue-suggestion {
    display: flex; align-items: flex-start; gap: 6px;
    padding: 8px 12px; background: #d4edda; border-radius: 6px;
    font-size: 13px; color: #155724;
  }
}

.flex-start { display: flex; align-items: center; }
</style>
