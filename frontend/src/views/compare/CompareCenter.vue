<template>
  <div class="compare-center">
    <div class="page-header flex-between">
      <div>
        <h2>文档比对中心</h2>
        <p class="subtitle">原文与译文智能比对，检测翻译质量与法律风险</p>
      </div>
      <el-button type="primary" :icon="'Plus'" @click="$router.push('/compare/create')">
        新建比对任务
      </el-button>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filters" size="default">
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="待处理" value="pending" />
            <el-option label="比对中" value="comparing" />
            <el-option label="已完成" value="completed" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filters.search" placeholder="搜索任务名" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadTasks">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" style="margin-top: 16px">
      <el-table :data="tasks" v-loading="loading" stripe>
        <el-table-column prop="name" label="任务名称" min-width="200" />
        <el-table-column label="语言对" width="130">
          <template #default="{ row }">{{ langMap[row.source_lang] }} → {{ langMap[row.target_lang] }}</template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusMap[row.status]" size="small">{{ statusText[row.status] || row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="比对结果" min-width="200">
          <template #default="{ row }">
            <div v-if="row.status === 'completed'" class="compare-result-summary">
              <el-tag type="danger" size="small" v-if="row.critical">严重 {{ row.critical }}</el-tag>
              <el-tag type="warning" size="small" v-if="row.high" style="margin-left:4px">高 {{ row.high }}</el-tag>
              <el-tag type="info" size="small" v-if="row.medium" style="margin-left:4px">中 {{ row.medium }}</el-tag>
              <el-tag size="small" v-if="row.low" style="margin-left:4px">低 {{ row.low }}</el-tag>
            </div>
            <span v-else class="text-secondary">—</span>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="160">
          <template #default="{ row }">{{ row.created_at }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="$router.push(`/compare/${row.id}`)">查看</el-button>
            <el-button v-if="row.status === 'pending'" text type="success" size="small" @click="executeTask(row)">执行</el-button>
            <el-button v-if="row.status === 'completed'" text size="small" @click="exportReport(row)">报告</el-button>
            <el-button text type="danger" size="small" @click="deleteTask(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { compareApi } from '@/api/compare'
import { ElMessage, ElMessageBox } from 'element-plus'

const tasks = ref<any[]>([])
const loading = ref(false)
const filters = reactive({ status: '', search: '' })

const langMap: Record<string, string> = { 'zh-CN': '中文', 'en-US': '英文', 'ja-JP': '日文', 'ko-KR': '韩文', 'fr-FR': '法文' }
const statusMap: Record<string, string> = { completed: 'success', comparing: 'warning', pending: 'info', failed: 'danger' }
const statusText: Record<string, string> = { completed: '已完成', comparing: '比对中', pending: '待处理', failed: '失败' }

async function loadTasks() {
  loading.value = true
  try {
    const res = await compareApi.getTasks(filters)
    tasks.value = res.data.items
  } catch {
    tasks.value = [
      { id: '1', name: '合同翻译比对-中英', source_lang: 'zh-CN', target_lang: 'en-US', status: 'completed', critical: 2, high: 5, medium: 6, low: 2, created_at: '2026-06-04 09:30' },
      { id: '2', name: '专利文档比对-日中', source_lang: 'ja-JP', target_lang: 'zh-CN', status: 'comparing', created_at: '2026-06-04 10:00' },
      { id: '3', name: '协议条款比对-英中', source_lang: 'en-US', target_lang: 'zh-CN', status: 'pending', created_at: '2026-06-04 10:15' }
    ]
  } finally {
    loading.value = false
  }
}

function resetFilters() { filters.status = ''; filters.search = ''; loadTasks() }

async function executeTask(row: any) {
  try { await compareApi.executeTask(row.id); ElMessage.success('已启动比对'); loadTasks() }
  catch { ElMessage.error('执行失败') }
}

async function exportReport(row: any) {
  try {
    const blob = await compareApi.getReport(row.id)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a'); a.href = url; a.download = `${row.name}-report.html`; a.click()
    URL.revokeObjectURL(url)
  } catch { ElMessage.error('导出失败') }
}

async function deleteTask(row: any) {
  try {
    await ElMessageBox.confirm('确定要删除？', '确认', { type: 'warning' })
    await compareApi.deleteTask(row.id)
    ElMessage.success('已删除'); loadTasks()
  } catch { /* cancelled */ }
}

onMounted(loadTasks)
</script>

<style scoped lang="scss">
.filter-card :deep(.el-card__body) { padding: 16px 20px 0; }
.compare-result-summary { display: flex; align-items: center; flex-wrap: wrap; gap: 2px; }
</style>
