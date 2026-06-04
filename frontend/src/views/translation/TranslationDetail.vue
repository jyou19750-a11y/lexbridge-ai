<template>
  <div class="translation-detail">
    <div class="page-header">
      <el-page-header @back="$router.back()">
        <template #content>
          <span>{{ task?.name || '翻译详情' }}</span>
        </template>
        <template #extra>
          <el-tag v-if="task" :type="statusType(task.status)" size="default">{{ statusText(task.status) }}</el-tag>
        </template>
      </el-page-header>
    </div>

    <!-- Task Info -->
    <el-card v-if="task" shadow="never" style="margin-top: 16px">
      <el-descriptions :column="4" size="small" border>
        <el-descriptions-item label="语言对">{{ getLang(task.source_lang) }} → {{ getLang(task.target_lang) }}</el-descriptions-item>
        <el-descriptions-item label="总段数">{{ task.segment_count }}</el-descriptions-item>
        <el-descriptions-item label="已翻译">{{ task.translated_count }}</el-descriptions-item>
        <el-descriptions-item label="总字数">{{ task.word_count?.toLocaleString() }}</el-descriptions-item>
        <el-descriptions-item label="翻译引擎">{{ engineLabel(task.engine_type) }}</el-descriptions-item>
        <el-descriptions-item label="置信度">{{ task.confidence_score ? (task.confidence_score * 100).toFixed(1) + '%' : '—' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDate(task.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="更新时间">{{ formatDate(task.updated_at) }}</el-descriptions-item>
      </el-descriptions>
      <div style="margin-top: 16px">
        <el-button type="primary" v-if="task.status === 'pending'" @click="executeTask">开始翻译</el-button>
        <el-button type="success" v-if="task.status === 'completed'" @click="exportTask">导出译文</el-button>
      </div>
    </el-card>

    <!-- Segment Editor -->
    <el-card shadow="never" style="margin-top: 16px">
      <template #header>
        <div class="flex-between">
          <span class="card-title">翻译片段编辑 ({{ segments.length }} 段)</span>
          <div>
            <el-select v-model="segmentFilter" size="small" style="width: 120px; margin-right: 8px">
              <el-option label="全部" value="" />
              <el-option label="待翻译" value="pending" />
              <el-option label="已翻译" value="translated" />
              <el-option label="已审核" value="reviewed" />
            </el-select>
            <el-input v-model="searchText" placeholder="搜索原文或译文" size="small" style="width: 200px" clearable />
          </div>
        </div>
      </template>

      <div v-loading="loadingSegments">
        <div v-for="seg in filteredSegments" :key="seg.id" class="segment-row">
          <div class="segment-index">#{{ seg.segment_index }}</div>
          <div class="segment-content">
            <div class="segment-source">
              <div class="segment-label">原文</div>
              <div class="segment-text source">{{ seg.source_text }}</div>
            </div>
            <div class="segment-target">
              <div class="segment-label">
                译文
                <el-tag v-if="seg.confidence_score" size="small" :type="confTag(seg.confidence_score)" style="margin-left: 8px">
                  {{ (seg.confidence_score * 100).toFixed(0) }}%
                </el-tag>
              </div>
              <el-input
                v-model="seg.translated_text"
                type="textarea"
                :rows="2"
                placeholder="请输入译文..."
                @blur="updateSegment(seg)"
              />
            </div>
          </div>
          <div class="segment-actions">
            <el-button text type="primary" size="small" @click="updateSegment(seg)">保存</el-button>
            <el-button v-if="seg.status !== 'reviewed'" text type="success" size="small" @click="approveSegment(seg)">确认</el-button>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { translationApi } from '@/api/translation'
import { ElMessage } from 'element-plus'
import type { TranslationTask, TranslationSegment } from '@/api/types/common'
import dayjs from 'dayjs'

const route = useRoute()
const taskId = route.params.id as string
const task = ref<TranslationTask | null>(null)
const segments = ref<TranslationSegment[]>([])
const loadingSegments = ref(false)
const segmentFilter = ref('')
const searchText = ref('')

const langs: Record<string, string> = { 'zh-CN': '中文', 'en-US': '英文', 'ja-JP': '日文', 'ko-KR': '韩文', 'fr-FR': '法文', 'de-DE': '德文', 'es-ES': '西文', 'ru-RU': '俄文', 'ar-SA': '阿文', 'pt-BR': '葡文' }

function getLang(c: string) { return langs[c] || c }
function formatDate(d: string) { return dayjs(d).format('YYYY-MM-DD HH:mm') }
function statusType(s: string) {
  const m: Record<string, string> = { completed: 'success', processing: 'warning', pending: 'info', failed: 'danger' }
  return m[s] || 'info'
}
function statusText(s: string) {
  const m: Record<string, string> = { completed: '已完成', processing: '处理中', pending: '待处理', failed: '失败' }
  return m[s] || s
}
function engineLabel(e: string) { return e === 'llm' ? '大模型' : e === 'hybrid' ? '混合模式' : '记忆库' }
function confTag(s: number) { return s >= 0.9 ? 'success' : s >= 0.7 ? 'warning' : 'danger' }

const filteredSegments = computed(() => {
  let result = segments.value
  if (segmentFilter.value) {
    result = result.filter(s => s.status === segmentFilter.value)
  }
  if (searchText.value) {
    const q = searchText.value.toLowerCase()
    result = result.filter(s =>
      s.source_text.toLowerCase().includes(q) ||
      (s.translated_text || '').toLowerCase().includes(q)
    )
  }
  return result
})

async function loadTask() {
  try {
    const res = await translationApi.getTask(taskId)
    task.value = res.data
  } catch {
    // Demo data
    task.value = {
      id: taskId, name: '中美合资合同翻译', source_lang: 'zh-CN', target_lang: 'en-US',
      status: 'completed', word_count: 15300, segment_count: 120, translated_count: 120,
      engine_type: 'llm', use_tm: true, source_file_id: '', source_format: 'docx',
      created_by: '', created_at: '2026-06-04T08:00:00Z', updated_at: '2026-06-04T10:00:00Z',
      project_id: undefined, translator_id: undefined, reviewer_id: undefined
    }
  }
}

async function loadSegments() {
  loadingSegments.value = true
  try {
    const res = await translationApi.getSegments(taskId, { page_size: 200 })
    segments.value = res.data.items
  } catch {
    // Demo data
    segments.value = [
      { id: '1', task_id: taskId, segment_index: 1, source_text: '本合同由以下双方于2024年1月1日签订：', translated_text: 'This Agreement is entered into as of January 1, 2024 by and between:', status: 'translated', confidence_score: 0.98, term_matches: [{ term: '合同', translation: 'Agreement', position: [0, 2] }], updated_at: '' },
      { id: '2', task_id: taskId, segment_index: 2, source_text: '甲方：上海科技有限公司（以下简称"甲方"）', translated_text: 'Party A: Shanghai Technology Co., Ltd. (hereinafter referred to as "Party A")', status: 'translated', confidence_score: 0.95, term_matches: [], updated_at: '' },
      { id: '3', task_id: taskId, segment_index: 3, source_text: '乙方：ABC Corporation（以下简称"乙方"）', translated_text: 'Party B: ABC Corporation (hereinafter referred to as "Party B")', status: 'translated', confidence_score: 0.97, term_matches: [], updated_at: '' },
      { id: '4', task_id: taskId, segment_index: 4, source_text: '双方本着平等互利的原则，经友好协商，就共同投资设立合资企业事宜达成如下协议：', translated_text: 'The parties, adhering to the principles of equality and mutual benefit, have through friendly consultations reached the following agreement regarding the joint investment and establishment of a joint venture:', status: 'translated', confidence_score: 0.92, term_matches: [{ term: '合资企业', translation: 'joint venture', position: [28, 32] }], updated_at: '' },
      { id: '5', task_id: taskId, segment_index: 5, source_text: '第一条 定义', translated_text: 'Article 1 Definitions', status: 'reviewed', confidence_score: 0.99, term_matches: [], updated_at: '' },
      { id: '6', task_id: taskId, segment_index: 6, source_text: '在本协议中，除非上下文另有解释，下列词语具有如下含义：', translated_text: 'In this Agreement, unless the context otherwise requires, the following terms shall have the meanings set forth below:', status: 'translated', confidence_score: 0.96, term_matches: [], updated_at: '' }
    ]
  } finally {
    loadingSegments.value = false
  }
}

async function executeTask() {
  try {
    await translationApi.executeTask(taskId)
    ElMessage.success('翻译任务已启动')
    loadTask()
    loadSegments()
  } catch (e: any) {
    ElMessage.error(e.message || '执行失败')
  }
}

async function exportTask() {
  try {
    const blob = await translationApi.exportTask(taskId)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `${task.value?.name || 'translation'}.docx`; a.click()
    URL.revokeObjectURL(url)
  } catch { ElMessage.error('导出失败') }
}

async function updateSegment(seg: TranslationSegment) {
  try {
    await translationApi.updateSegment(seg.id, { translated_text: seg.translated_text, status: seg.status })
    ElMessage.success('已保存')
  } catch { /* Demo mode */ }
}

async function approveSegment(seg: TranslationSegment) {
  seg.status = 'reviewed'
  await updateSegment(seg)
}

onMounted(() => {
  loadTask()
  loadSegments()
})
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; }

.segment-row {
  display: flex;
  gap: 12px;
  padding: 16px;
  border: 1px solid var(--lex-border);
  border-radius: 8px;
  margin-bottom: 12px;
  background: var(--lex-bg-card);
  transition: border-color 0.2s;

  &:hover {
    border-color: var(--lex-primary);
  }

  .segment-index {
    font-size: 13px;
    color: var(--lex-text-secondary);
    font-weight: 600;
    min-width: 36px;
    text-align: center;
  }

  .segment-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .segment-label {
    font-size: 12px;
    color: var(--lex-text-secondary);
    font-weight: 500;
    margin-bottom: 4px;
  }

  .segment-text {
    padding: 10px 12px;
    background: var(--lex-bg);
    border-radius: 6px;
    font-size: 14px;
    line-height: 1.6;
    &.source { color: var(--lex-text); border-left: 3px solid var(--lex-primary); }
  }

  .segment-actions {
    display: flex;
    flex-direction: column;
    gap: 4px;
    justify-content: center;
    min-width: 60px;
  }
}
</style>
