<template>
  <div class="risk-center">
    <div class="page-header flex-between">
      <div>
        <h2>风险分析中心</h2>
        <p class="subtitle">法律文书翻译风险自动检测与分析</p>
      </div>
      <el-button type="primary" @click="$router.push('/compare/create')">新建风险分析</el-button>
    </div>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="16">
        <el-card shadow="never">
          <template #header><span class="card-title">风险分析列表</span></template>
          <el-table :data="analyses" stripe>
            <el-table-column prop="name" label="分析名称" min-width="180" />
            <el-table-column label="风险等级" width="100">
              <template #default="{ row }">
                <el-tag :type="riskTag(row.risk_level)" size="small" effect="dark">{{ row.risk_level || '—' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="风险评分" width="100">
              <template #default="{ row }">
                <el-progress :percentage="row.risk_score || 0" :status="row.risk_score > 70 ? 'exception' : row.risk_score > 40 ? 'warning' : 'success'" :stroke-width="8" />
              </template>
            </el-table-column>
            <el-table-column prop="findings_count" label="发现问题" width="80" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'completed' ? 'success' : 'warning'" size="small">{{ row.status === 'completed' ? '已完成' : '处理中' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button text type="primary" size="small" @click="$router.push(`/risk/${row.id}`)">查看</el-button>
                <el-button text size="small" @click="exportReport(row)">报告</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card shadow="never">
          <template #header><span class="card-title">风险概览</span></template>
          <div ref="riskChartRef" style="height: 200px"></div>
          <el-divider />
          <div class="risk-summary">
            <div class="summary-item">
              <span>责任主体变化</span>
              <el-progress :percentage="85" color="#ef4444" :stroke-width="6" />
            </div>
            <div class="summary-item">
              <span>金额变化</span>
              <el-progress :percentage="65" color="#f59e0b" :stroke-width="6" />
            </div>
            <div class="summary-item">
              <span>日期变化</span>
              <el-progress :percentage="40" color="#6366f1" :stroke-width="6" />
            </div>
            <div class="summary-item">
              <span>法律效力变化</span>
              <el-progress :percentage="55" color="#10b981" :stroke-width="6" />
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { riskApi } from '@/api/risk'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const analyses = ref<any[]>([])
const riskChartRef = ref()

function riskTag(level: string) {
  const m: Record<string, string> = { critical: 'danger', high: 'warning', medium: '', low: 'info' }
  return m[level] || 'info'
}

async function loadAnalyses() {
  try {
    const res = await riskApi.getAnalyses()
    analyses.value = res.data.items
  } catch {
    analyses.value = [
      { id: '1', name: '合资合同风险分析', risk_level: 'high', risk_score: 72.5, findings_count: 8, status: 'completed' },
      { id: '2', name: '并购协议风险分析', risk_level: 'medium', risk_score: 45.2, findings_count: 5, status: 'completed' },
      { id: '3', name: '专利许可风险分析', risk_level: 'critical', risk_score: 85.0, findings_count: 12, status: 'processing' }
    ]
  }
}

async function exportReport(row: any) {
  try {
    const blob = await riskApi.getReport(row.id)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a'); a.href = url; a.download = `${row.name}-风险报告.pdf`; a.click()
    URL.revokeObjectURL(url)
  } catch { ElMessage.error('导出失败') }
}

onMounted(() => {
  loadAnalyses()
  if (riskChartRef.value) {
    const chart = echarts.init(riskChartRef.value)
    chart.setOption({
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie', radius: ['50%', '75%'],
        data: [
          { value: 8, name: '责任主体变化' },
          { value: 5, name: '金额变化' },
          { value: 3, name: '日期变化' },
          { value: 4, name: '效力变化' }
        ]
      }]
    })
  }
})
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; }
.risk-summary .summary-item {
  margin-bottom: 12px;
  span { display: block; font-size: 13px; color: var(--lex-text-secondary); margin-bottom: 4px; }
}
</style>
