<template>
  <div class="dashboard">
    <div class="page-header">
      <h2>工作台</h2>
      <p class="subtitle">欢迎回来，{{ authStore.username }}！以下是今日的工作概览。</p>
    </div>

    <!-- Stats Cards -->
    <el-row :gutter="20" class="stats-row">
      <el-col :xs="24" :sm="12" :lg="6" v-for="stat in stats" :key="stat.label">
        <el-card class="stat-card" shadow="never">
          <div class="flex-between">
            <div>
              <div class="stat-value">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
            <div class="stat-icon" :style="{ background: stat.color }">
              <el-icon :size="20" color="white"><component :is="stat.icon" /></el-icon>
            </div>
          </div>
          <div class="stat-change" :class="stat.trend === 'up' ? 'up' : 'down'">
            <el-icon><component :is="stat.trend === 'up' ? 'Top' : 'Bottom'" /></el-icon>
            {{ stat.change }} 较上月
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts -->
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :xs="24" :lg="14">
        <el-card shadow="never">
          <template #header>
            <div class="flex-between">
              <span class="card-title">翻译量趋势</span>
              <el-radio-group v-model="chartPeriod" size="small">
                <el-radio-button value="week">周</el-radio-button>
                <el-radio-button value="month">月</el-radio-button>
                <el-radio-button value="year">年</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="trendChartRef" style="height: 320px"></div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="10">
        <el-card shadow="never">
          <template #header>
            <span class="card-title">语种分布</span>
          </template>
          <div ref="langChartRef" style="height: 320px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Recent Tasks & Quick Actions -->
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :xs="24" :lg="16">
        <el-card shadow="never">
          <template #header>
            <div class="flex-between">
              <span class="card-title">最近任务</span>
              <el-button text type="primary" @click="$router.push('/translation')">查看全部</el-button>
            </div>
          </template>
          <el-table :data="recentTasks" style="width: 100%" size="small">
            <el-table-column prop="name" label="任务名称" min-width="180" />
            <el-table-column prop="source_lang" label="源语言" width="80">
              <template #default="{ row }">{{ getLangLabel(row.source_lang) }}</template>
            </el-table-column>
            <el-table-column prop="target_lang" label="目标语言" width="80">
              <template #default="{ row }">{{ getLangLabel(row.target_lang) }}</template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="word_count" label="字数" width="80" />
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button text type="primary" size="small" @click="$router.push(`/translation/${row.id}`)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="8">
        <el-card shadow="never">
          <template #header>
            <span class="card-title">快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button
              v-for="action in quickActions"
              :key="action.label"
              :icon="action.icon"
              type="primary"
              plain
              style="width: 100%; margin-bottom: 12px; justify-content: flex-start; height: 44px"
              @click="$router.push(action.path)"
            >
              {{ action.label }}
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useAuthStore } from '@/store/auth'
import * as echarts from 'echarts'

const authStore = useAuthStore()
const trendChartRef = ref()
const langChartRef = ref()
const chartPeriod = ref('month')

let trendChart: echarts.ECharts | null = null
let langChart: echarts.ECharts | null = null

const stats = [
  { label: '翻译总量', value: '2,580,000', change: '+12.5%', trend: 'up', icon: 'Document', color: 'linear-gradient(135deg, #667eea, #764ba2)' },
  { label: '活跃项目', value: '12', change: '+3', trend: 'up', icon: 'FolderOpened', color: 'linear-gradient(135deg, #f093fb, #f5576c)' },
  { label: '术语条目', value: '48,520', change: '+8.2%', trend: 'up', icon: 'Collection', color: 'linear-gradient(135deg, #4facfe, #00f2fe)' },
  { label: '平均质量分', value: '92.5', change: '+2.1%', trend: 'up', icon: 'Star', color: 'linear-gradient(135deg, #43e97b, #38f9d7)' }
]

const recentTasks = [
  { id: '1', name: '中美合资合同翻译', source_lang: 'zh-CN', target_lang: 'en-US', status: 'completed', word_count: 15300 },
  { id: '2', name: '专利申请书-日译中', source_lang: 'ja-JP', target_lang: 'zh-CN', status: 'processing', word_count: 8200 },
  { id: '3', name: '仲裁裁决书-中译法', source_lang: 'zh-CN', target_lang: 'fr-FR', status: 'pending', word_count: 4500 },
  { id: '4', name: '公司章程-英译中', source_lang: 'en-US', target_lang: 'zh-CN', status: 'review', word_count: 12000 },
  { id: '5', name: '律师函-中译英', source_lang: 'zh-CN', target_lang: 'en-US', status: 'completed', word_count: 2100 }
]

const quickActions = [
  { label: '新建翻译任务', icon: 'DocumentAdd', path: '/translation/create' },
  { label: '创建文档比对', icon: 'Switch', path: '/compare/create' },
  { label: '启动风险分析', icon: 'Warning', path: '/risk' },
  { label: '管理术语库', icon: 'Collection', path: '/terminology' }
]

const langLabels: Record<string, string> = {
  'zh-CN': '中文', 'en-US': '英文', 'ja-JP': '日文', 'ko-KR': '韩文',
  'fr-FR': '法文', 'de-DE': '德文', 'es-ES': '西文', 'ru-RU': '俄文', 'ar-SA': '阿文'
}

function getLangLabel(code: string) {
  return langLabels[code] || code
}

function statusType(status: string) {
  const map: Record<string, string> = { completed: 'success', processing: 'warning', pending: 'info', review: '', failed: 'danger' }
  return map[status] || 'info'
}

function statusText(status: string) {
  const map: Record<string, string> = { completed: '已完成', processing: '处理中', pending: '待处理', review: '审核中', failed: '失败' }
  return map[status] || status
}

function initTrendChart() {
  if (!trendChartRef.value) return
  trendChart = echarts.init(trendChartRef.value)
  const months = ['1月', '2月', '3月', '4月', '5月', '6月']
  trendChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['翻译量', '比对量', '风险分析'], bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '10%', containLabel: true },
    xAxis: { type: 'category', boundaryGap: false, data: months },
    yAxis: { type: 'value' },
    series: [
      { name: '翻译量', type: 'line', smooth: true, data: [280000, 320000, 350000, 300000, 380000, 320000],
        areaStyle: { opacity: 0.1 }, itemStyle: { color: '#667eea' } },
      { name: '比对量', type: 'line', smooth: true, data: [120000, 150000, 180000, 140000, 190000, 160000],
        areaStyle: { opacity: 0.1 }, itemStyle: { color: '#f093fb' } },
      { name: '风险分析', type: 'line', smooth: true, data: [30, 45, 55, 40, 60, 50],
        areaStyle: { opacity: 0.1 }, itemStyle: { color: '#4facfe' } }
    ]
  })
}

function initLangChart() {
  if (!langChartRef.value) return
  langChart = echarts.init(langChartRef.value)
  langChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { orient: 'vertical', right: '5%', top: 'center' },
    series: [{
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: [
        { value: 1048, name: '中→英' }, { value: 735, name: '英→中' },
        { value: 580, name: '中→日' }, { value: 484, name: '其他语种' },
        { value: 300, name: '中→韩' }, { value: 250, name: '中→法' }
      ]
    }]
  })
}

onMounted(() => {
  initTrendChart()
  initLangChart()
})

watch(chartPeriod, () => {
  initTrendChart()
})
</script>

<style scoped lang="scss">
.dashboard {
  .stats-row {
    .stat-icon {
      width: 48px;
      height: 48px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
    }
  }

  .card-title {
    font-size: 15px;
    font-weight: 600;
    color: var(--lex-text);
  }

  .quick-actions {
    .el-button {
      border-radius: 8px;
    }
  }
}
</style>
