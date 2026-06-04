<template>
  <div class="translation-center">
    <div class="page-header flex-between">
      <div>
        <h2>翻译中心</h2>
        <p class="subtitle">管理所有法律文书翻译任务</p>
      </div>
      <el-button type="primary" :icon="'DocumentAdd'" @click="$router.push('/translation/create')">
        新建翻译任务
      </el-button>
    </div>

    <!-- Filters -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filters" size="default">
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部状态" clearable style="width: 130px">
            <el-option label="待处理" value="pending" />
            <el-option label="处理中" value="processing" />
            <el-option label="已完成" value="completed" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item label="源语言">
          <el-select v-model="filters.source_lang" placeholder="全部" clearable style="width: 110px">
            <el-option v-for="l in languages" :key="l.code" :label="l.name" :value="l.code" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标语言">
          <el-select v-model="filters.target_lang" placeholder="全部" clearable style="width: 110px">
            <el-option v-for="l in languages" :key="l.code" :label="l.name" :value="l.code" />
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

    <!-- Table -->
    <el-card shadow="never" style="margin-top: 16px">
      <el-table :data="tasks" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="name" label="任务名称" min-width="200" />
        <el-table-column label="语言对" width="130">
          <template #default="{ row }">{{ getLangLabel(row.source_lang) }} → {{ getLangLabel(row.target_lang) }}</template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="进度" width="150">
          <template #default="{ row }">
            <el-progress
              :percentage="row.translated_count > 0 ? Math.round(row.translated_count / row.segment_count * 100) : 0"
              :status="row.status === 'failed' ? 'exception' : undefined"
            />
          </template>
        </el-table-column>
        <el-table-column prop="word_count" label="字数" width="80" />
        <el-table-column prop="engine_type" label="引擎" width="80">
          <template #default="{ row }">{{ row.engine_type === 'llm' ? '大模型' : row.engine_type === 'tm' ? '记忆库' : '混合' }}</template>
        </el-table-column>
        <el-table-column label="创建时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="$router.push(`/translation/${row.id}`)">查看</el-button>
            <el-button v-if="row.status === 'pending'" text type="success" size="small" @click="executeTask(row)">执行</el-button>
            <el-button v-if="row.status === 'completed'" text size="small" @click="exportTask(row)">导出</el-button>
            <el-button text type="danger" size="small" @click="deleteTask(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="flex-between mt-4">
        <span class="text-secondary">共 {{ total }} 条记录</span>
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @change="loadTasks"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { translationApi } from '@/api/translation'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { TranslationTask } from '@/api/types/common'
import dayjs from 'dayjs'

const tasks = ref<TranslationTask[]>([])
const loading = ref(false)
const total = ref(0)

const filters = reactive({
  status: '',
  source_lang: '',
  target_lang: '',
  search: ''
})
const pagination = reactive({ page: 1, page_size: 20 })

const languages = [
  { code: 'zh-CN', name: '中文' }, { code: 'en-US', name: '英文' },
  { code: 'ja-JP', name: '日文' }, { code: 'ko-KR', name: '韩文' },
  { code: 'fr-FR', name: '法文' }, { code: 'de-DE', name: '德文' },
  { code: 'es-ES', name: '西文' }, { code: 'ru-RU', name: '俄文' },
  { code: 'ar-SA', name: '阿文' }, { code: 'pt-BR', name: '葡文' }
]

const langLabels: Record<string, string> = Object.fromEntries(languages.map(l => [l.code, l.name]))

function getLangLabel(code: string) { return langLabels[code] || code }
function formatDate(d: string) { return dayjs(d).format('YYYY-MM-DD HH:mm') }
function statusType(s: string) {
  const m: Record<string, string> = { completed: 'success', processing: 'warning', pending: 'info', queued: 'info', failed: 'danger' }
  return m[s] || 'info'
}
function statusText(s: string) {
  const m: Record<string, string> = { completed: '已完成', processing: '处理中', pending: '待处理', queued: '排队中', failed: '失败' }
  return m[s] || s
}

async function loadTasks() {
  loading.value = true
  try {
    const res = await translationApi.getTasks({
      ...filters,
      page: pagination.page,
      page_size: pagination.page_size
    })
    tasks.value = res.data.items
    total.value = res.data.total
  } catch (e: any) {
    ElMessage.error(e.message || '加载失败')
    // Demo data fallback
    tasks.value = [
      { id: '1', name: '中美合资合同翻译', source_lang: 'zh-CN', target_lang: 'en-US', status: 'completed', word_count: 15300, segment_count: 120, translated_count: 120, engine_type: 'llm', use_tm: true, source_file_id: '', source_format: 'docx', created_by: '', created_at: '2026-06-04T08:00:00Z', updated_at: '2026-06-04T10:00:00Z' },
      { id: '2', name: '专利申请书-日译中', source_lang: 'ja-JP', target_lang: 'zh-CN', status: 'processing', word_count: 8200, segment_count: 85, translated_count: 42, engine_type: 'hybrid', use_tm: true, source_file_id: '', source_format: 'pdf', created_by: '', created_at: '2026-06-04T09:00:00Z', updated_at: '2026-06-04T10:00:00Z' },
      { id: '3', name: '仲裁裁决书-中译法', source_lang: 'zh-CN', target_lang: 'fr-FR', status: 'pending', word_count: 4500, segment_count: 35, translated_count: 0, engine_type: 'llm', use_tm: false, source_file_id: '', source_format: 'docx', created_by: '', created_at: '2026-06-03T16:00:00Z', updated_at: '2026-06-03T16:00:00Z' },
      { id: '4', name: '律师函-中译英', source_lang: 'zh-CN', target_lang: 'en-US', status: 'completed', word_count: 2100, segment_count: 18, translated_count: 18, engine_type: 'llm', use_tm: true, source_file_id: '', source_format: 'txt', created_by: '', created_at: '2026-06-03T14:00:00Z', updated_at: '2026-06-03T15:00:00Z' },
      { id: '5', name: '投资协议-英译中', source_lang: 'en-US', target_lang: 'zh-CN', status: 'failed', word_count: 6800, segment_count: 55, translated_count: 30, engine_type: 'llm', use_tm: true, source_file_id: '', source_format: 'docx', created_by: '', created_at: '2026-06-02T10:00:00Z', updated_at: '2026-06-02T11:00:00Z' }
    ]
    total.value = 5
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  filters.status = ''
  filters.source_lang = ''
  filters.target_lang = ''
  filters.search = ''
  pagination.page = 1
  loadTasks()
}

async function executeTask(row: TranslationTask) {
  try {
    await translationApi.executeTask(row.id)
    ElMessage.success('任务已开始执行')
    loadTasks()
  } catch (e: any) {
    ElMessage.error(e.message || '执行失败')
  }
}

async function exportTask(row: TranslationTask) {
  try {
    const blob = await translationApi.exportTask(row.id)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `${row.name}.docx`; a.click()
    URL.revokeObjectURL(url)
  } catch {
    ElMessage.error('导出失败')
  }
}

async function deleteTask(row: TranslationTask) {
  try {
    await ElMessageBox.confirm('确定要删除此翻译任务吗？此操作不可撤销。', '确认删除', { type: 'warning' })
    await translationApi.deleteTask(row.id)
    ElMessage.success('已删除')
    loadTasks()
  } catch { /* cancelled */ }
}

onMounted(loadTasks)
</script>

<style scoped lang="scss">
.filter-card {
  :deep(.el-card__body) { padding: 16px 20px 0; }
}
</style>
