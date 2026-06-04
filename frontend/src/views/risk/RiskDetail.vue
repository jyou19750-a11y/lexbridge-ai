<template>
  <div class="risk-detail">
    <div class="page-header">
      <el-page-header @back="$router.back()" :content="analysis?.name || '风险分析详情'" />
    </div>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="6" v-for="card in scoreCards" :key="card.label">
        <el-card shadow="never" class="text-center">
          <div :style="{ fontSize: '28px', fontWeight: 700, color: card.color }">{{ card.value }}</div>
          <div style="font-size: 13px; color: var(--lex-text-secondary)">{{ card.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Findings -->
    <el-card shadow="never" style="margin-top: 16px">
      <template #header>
        <div class="flex-between">
          <span class="card-title">风险发现 ({{ findings.length }})</span>
          <el-select v-model="categoryFilter" size="small" style="width: 140px" placeholder="风险类别">
            <el-option label="全部" value="" />
            <el-option label="责任主体变化" value="liability" />
            <el-option label="金额变化" value="amount" />
            <el-option label="日期变化" value="date" />
            <el-option label="法律效力变化" value="legal_effect" />
          </el-select>
        </div>
      </template>

      <div v-for="finding in filteredFindings" :key="finding.id" class="finding-card">
        <div class="finding-header">
          <el-tag :type="sevTag(finding.severity)" size="small" effect="dark">{{ sevLabel(finding.severity) }}</el-tag>
          <el-tag type="info" size="small">{{ finding.category }}</el-tag>
          <span style="margin-left: auto; font-size: 12px; color: var(--lex-text-secondary)">
            置信度: {{ (finding.confidence * 100).toFixed(0) }}%
          </span>
        </div>
        <div class="finding-body">
          <div class="finding-texts">
            <p class="source"><strong>原文:</strong> {{ finding.source_text }}</p>
            <p class="target"><strong>译文:</strong> {{ finding.target_text }}</p>
          </div>
          <div class="finding-desc">
            <p>{{ finding.description }}</p>
          </div>
          <div v-if="finding.legal_impact" class="finding-impact">
            <el-icon><WarningFilled /></el-icon>
            <span><strong>法律影响:</strong> {{ finding.legal_impact }}</span>
          </div>
          <div v-if="finding.suggestion" class="finding-suggestion">
            <el-icon><Opportunity /></el-icon>
            <span><strong>建议:</strong> {{ finding.suggestion }}</span>
          </div>
        </div>
        <div class="finding-footer">
          <el-button size="small" @click="acceptFinding(finding)">接受</el-button>
          <el-button size="small" type="danger" plain @click="dismissFinding(finding)">忽略</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { riskApi } from '@/api/risk'
import { ElMessage } from 'element-plus'

const route = useRoute()
const analysisId = route.params.id as string

const analysis = ref<any>(null)
const findings = ref<any[]>([])
const categoryFilter = ref('')

const scoreCards = computed(() => [
  { label: '风险评分', value: analysis.value?.risk_score || 0, color: '#ef4444' },
  { label: '风险等级', value: analysis.value?.risk_level || '—', color: '#f59e0b' },
  { label: '发现问题', value: analysis.value?.findings_count || 0, color: '#6366f1' },
  { label: '已处理', value: findings.value.filter((f: any) => f.status !== 'open').length, color: '#10b981' }
])

const filteredFindings = computed(() => {
  if (!categoryFilter.value) return findings.value
  return findings.value.filter((f: any) => f.category === categoryFilter.value)
})

function sevTag(s: string) {
  const m: Record<string, string> = { critical: 'danger', high: 'warning', medium: '', low: 'info' }
  return m[s] || 'info'
}
function sevLabel(s: string) {
  const m: Record<string, string> = { critical: '严重', high: '高', medium: '中', low: '低' }
  return m[s] || s
}

async function loadData() {
  try {
    const [aRes, fRes] = await Promise.all([
      riskApi.getAnalysis(analysisId),
      riskApi.getFindings(analysisId)
    ])
    analysis.value = aRes.data
    findings.value = fRes.data.findings
  } catch {
    analysis.value = { id: analysisId, name: '合资合同风险分析', risk_score: 72.5, risk_level: 'high', findings_count: 8 }
    findings.value = [
      { id: '1', analysis_id: analysisId, category: 'liability', severity: 'critical', source_text: '甲方应承担全部责任', target_text: 'Both parties shall bear joint liability', description: '责任主体从单方(甲方)变为双方(Both parties)，法律效力发生重大变化', legal_impact: '可能导致责任划分争议', suggestion: '确认责任分配是否符合合同原意', confidence: 0.95, status: 'open' },
      { id: '2', analysis_id: analysisId, category: 'amount', severity: 'critical', source_text: '违约金为合同总金额的30%', target_text: 'The liquidated damages shall be 20% of the total contract amount', description: '金额不一致：原文30%，译文20%，差异达33%', legal_impact: '可能导致赔偿金额执行争议', suggestion: '立即修正为30%', confidence: 0.98, status: 'open' },
      { id: '3', analysis_id: analysisId, category: 'date', severity: 'high', source_text: '应于2024年12月31日完成', target_text: 'shall be completed by December 31, 2025', description: '年份不一致：2024 vs 2025', legal_impact: '履约期限产生一年差异', suggestion: '确认正确的截止日期', confidence: 0.92, status: 'open' },
      { id: '4', analysis_id: analysisId, category: 'legal_effect', severity: 'high', source_text: '本协议适用中华人民共和国法律', target_text: 'This Agreement shall be governed by the laws of China', description: '"中华人民共和国法律"应译为完整表述"PRC"以避免歧义', suggestion: '改为 the laws of the People\'s Republic of China', confidence: 0.88, status: 'open' }
    ]
  }
}

async function acceptFinding(f: any) {
  try { await riskApi.updateFinding(f.id, { status: 'reviewed' }); f.status = 'reviewed'; ElMessage.success('已接受') }
  catch { f.status = 'reviewed' }
}
async function dismissFinding(f: any) {
  try { await riskApi.updateFinding(f.id, { status: 'dismissed' }); f.status = 'dismissed'; ElMessage.success('已忽略') }
  catch { f.status = 'dismissed' }
}

onMounted(loadData)
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; }
.text-center { text-align: center; }

.finding-card {
  border: 1px solid var(--lex-border);
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;

  .finding-header { display: flex; gap: 8px; align-items: center; margin-bottom: 12px; }
  .finding-body {
    .finding-texts {
      display: flex; gap: 16px; margin-bottom: 12px;
      p { flex: 1; padding: 10px; background: var(--lex-bg); border-radius: 6px; font-size: 14px; line-height: 1.6; margin: 0 }
      .source { border-left: 3px solid #6366f1; }
      .target { border-left: 3px solid #ef4444; }
    }
    .finding-desc { padding: 8px 12px; background: #fff3cd; border-radius: 6px; font-size: 13px; color: #856404; margin-bottom: 8px; p { margin: 0 } }
    .finding-impact { display: flex; gap: 6px; padding: 8px 12px; background: #f8d7da; border-radius: 6px; font-size: 13px; color: #721c24; margin-bottom: 8px; }
    .finding-suggestion { display: flex; gap: 6px; padding: 8px 12px; background: #d4edda; border-radius: 6px; font-size: 13px; color: #155724; }
  }
  .finding-footer {
    display: flex; gap: 8px; justify-content: flex-end; margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--lex-border);
  }
}
</style>
