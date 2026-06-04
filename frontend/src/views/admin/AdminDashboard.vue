<template>
  <div>
    <h3 style="margin-bottom: 20px">管理仪表盘</h3>

    <el-row :gutter="16">
      <el-col :span="6" v-for="s in stats" :key="s.label">
        <el-card shadow="never">
          <div class="stat-value" :style="{ color: s.color }">{{ s.value }}</div>
          <div class="stat-label">{{ s.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="12">
        <el-card shadow="never">
          <template #header><span class="card-title">系统健康</span></template>
          <div v-for="h in health" :key="h.label" class="health-item">
            <div class="flex-between" style="margin-bottom: 4px">
              <span>{{ h.label }}</span>
              <span>{{ h.value }}%</span>
            </div>
            <el-progress :percentage="h.value" :color="h.color" :stroke-width="8" />
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card shadow="never">
          <template #header><span class="card-title">用量趋势</span></template>
          <div ref="chartRef" style="height: 240px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'

const chartRef = ref()
const stats = [
  { label: '总用户数', value: 156, color: '#667eea' },
  { label: '活跃项目', value: 12, color: '#f093fb' },
  { label: '本月翻译量', value: '320K', color: '#4facfe' },
  { label: 'API 延迟 P99', value: '320ms', color: '#43e97b' }
]

const health = [
  { label: 'CPU 使用率', value: 45.2, color: '#10b981' },
  { label: '内存使用率', value: 62.8, color: '#f59e0b' },
  { label: '磁盘使用率', value: 38.5, color: '#6366f1' }
]

onMounted(() => {
  if (chartRef.value) {
    const chart = echarts.init(chartRef.value)
    chart.setOption({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: ['6/1', '6/2', '6/3', '6/4', '6/5', '6/6', '6/7'] },
      yAxis: { type: 'value' },
      series: [
        { name: '翻译量', type: 'bar', data: [25, 30, 28, 35, 32, 40, 38], itemStyle: { color: '#667eea' } },
        { name: '比对量', type: 'line', data: [12, 15, 13, 18, 14, 20, 19], itemStyle: { color: '#f093fb' } }
      ]
    })
  }
})
</script>

<style scoped>
.stat-value { font-size: 28px; font-weight: 700; }
.stat-label { font-size: 13px; color: var(--lex-text-secondary); margin-top: 4px; }
.card-title { font-size: 15px; font-weight: 600; }
.health-item { margin-bottom: 16px; }
</style>
