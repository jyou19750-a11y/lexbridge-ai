<template>
  <div class="terminology-center">
    <div class="page-header flex-between">
      <div>
        <h2>术语库中心</h2>
        <p class="subtitle">管理多语种法律术语库</p>
      </div>
      <el-button type="primary" @click="showCreateBase = true">创建术语库</el-button>
    </div>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="6">
        <!-- Base List -->
        <el-card shadow="never">
          <template #header><span class="card-title">术语库列表</span></template>
          <el-menu :default-active="activeBase" @select="selectBase" style="border-right: none">
            <el-menu-item v-for="base in bases" :key="base.id" :index="base.id">
              <el-icon><Collection /></el-icon>
              <span>{{ base.name }}</span>
              <el-tag size="small" style="margin-left: auto">{{ base.entry_count }}</el-tag>
            </el-menu-item>
          </el-menu>
        </el-card>
      </el-col>

      <el-col :span="18">
        <!-- Term Entries -->
        <el-card shadow="never">
          <template #header>
            <div class="flex-between">
              <span class="card-title">{{ activeBaseName || '术语条目' }}</span>
              <div style="display: flex; gap: 8px">
                <el-input v-model="searchQuery" placeholder="搜索术语..." size="small" style="width: 200px" clearable>
                  <template #prefix><el-icon><Search /></el-icon></template>
                </el-input>
                <el-button size="small" type="primary" @click="showCreateTerm = true">添加术语</el-button>
                <el-button size="small" @click="handleImport">导入</el-button>
                <el-button size="small" @click="handleExport">导出</el-button>
              </div>
            </div>
          </template>

          <el-table :data="filteredTerms" v-loading="loading" stripe size="small">
            <el-table-column prop="source_term" label="源术语" min-width="150">
              <template #default="{ row }">
                <span class="term-text">{{ row.source_term }}</span>
                <el-tag size="small" v-if="row.domain" style="margin-left: 6px">{{ row.domain }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="目标术语" min-width="200">
              <template #default="{ row }">
                <div v-for="(val, key) in row.target_terms" :key="key" class="target-term">
                  <el-tag size="small" type="info">{{ langMap[key] || key }}</el-tag>
                  <span>{{ val }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="definition" label="定义" min-width="200" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="80">
              <template #default="{ row }">
                <el-tag size="small" :type="row.status === 'approved' ? 'success' : 'warning'">{{ row.status === 'approved' ? '已审核' : '草稿' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button text size="small" @click="editTerm(row)">编辑</el-button>
                <el-button text type="danger" size="small" @click="deleteTerm(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- Create Base Dialog -->
    <el-dialog v-model="showCreateBase" title="创建术语库" width="500px">
      <el-form :model="newBase" label-width="80px">
        <el-form-item label="名称"><el-input v-model="newBase.name" /></el-form-item>
        <el-form-item label="源语言">
          <el-select v-model="newBase.source_lang" style="width: 100%">
            <el-option v-for="l in langs" :key="l.code" :label="l.name" :value="l.code" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标语言">
          <el-select v-model="newBase.target_langs" multiple style="width: 100%">
            <el-option v-for="l in langs" :key="l.code" :label="l.name" :value="l.code" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述"><el-input v-model="newBase.description" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateBase = false">取消</el-button>
        <el-button type="primary" @click="createBase">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { terminologyApi } from '@/api/terminology'
import { ElMessage, ElMessageBox } from 'element-plus'

const bases = ref<any[]>([])
const terms = ref<any[]>([])
const activeBase = ref('')
const loading = ref(false)
const searchQuery = ref('')
const showCreateBase = ref(false)
const showCreateTerm = ref(false)

const newBase = reactive({ name: '', source_lang: 'zh-CN', target_langs: [] as string[], description: '' })

const langs = [
  { code: 'zh-CN', name: '中文' }, { code: 'en-US', name: 'English' },
  { code: 'ja-JP', name: '日本語' }, { code: 'ko-KR', name: '한국어' },
  { code: 'fr-FR', name: 'Français' }, { code: 'de-DE', name: 'Deutsch' }
]
const langMap: Record<string, string> = Object.fromEntries(langs.map(l => [l.code, l.name]))

const activeBaseName = computed(() => bases.value.find(b => b.id === activeBase.value)?.name || '')
const filteredTerms = computed(() => {
  if (!searchQuery.value) return terms.value
  const q = searchQuery.value.toLowerCase()
  return terms.value.filter((t: any) => t.source_term.toLowerCase().includes(q))
})

async function loadBases() {
  try {
    const res = await terminologyApi.getBases()
    bases.value = res.data.items
    if (bases.value.length > 0 && !activeBase.value) {
      activeBase.value = bases.value[0].id
      loadTerms()
    }
  } catch {
    bases.value = [
      { id: '1', name: '中国合同法术语库', source_lang: 'zh-CN', target_langs: ['en-US'], entry_count: 1520, is_public: false },
      { id: '2', name: '公司法术语库', source_lang: 'zh-CN', target_langs: ['en-US', 'ja-JP'], entry_count: 890, is_public: true },
      { id: '3', name: '知识产权术语库', source_lang: 'en-US', target_langs: ['zh-CN'], entry_count: 2340, is_public: false }
    ]
    activeBase.value = '1'
  }
}

async function loadTerms() {
  if (!activeBase.value) return
  loading.value = true
  try {
    const res = await terminologyApi.getEntries(activeBase.value)
    terms.value = res.data.items
  } catch {
    terms.value = [
      { id: 't1', source_term: '不可抗力', target_terms: { 'en-US': 'Force Majeure' }, definition: '不能预见、不能避免并不能克服的客观情况', domain: '合同法', status: 'approved' },
      { id: 't2', source_term: '违约责任', target_terms: { 'en-US': 'Breach of Contract Liability' }, definition: '合同一方不履行合同义务或履行不符合约定时应承担的法律责任', domain: '合同法', status: 'approved' },
      { id: 't3', source_term: '仲裁', target_terms: { 'en-US': 'Arbitration', 'ja-JP': '仲裁' }, definition: '由当事人选定的仲裁机构对纠纷进行裁决', domain: '争议解决', status: 'approved' },
      { id: 't4', source_term: '管辖权', target_terms: { 'en-US': 'Jurisdiction' }, domain: '诉讼程序', status: 'approved' },
      { id: 't5', source_term: '连带责任', target_terms: { 'en-US': 'Joint and Several Liability' }, definition: '多个责任主体对同一债务承担连带清偿责任', domain: '合同法', status: 'draft' }
    ]
  } finally {
    loading.value = false
  }
}

function selectBase(id: string) {
  activeBase.value = id
  loadTerms()
}

async function createBase() {
  try {
    await terminologyApi.createBase(newBase)
    ElMessage.success('创建成功')
    showCreateBase.value = false
    loadBases()
  } catch { ElMessage.error('创建失败') }
}

function editTerm(row: any) { ElMessage.info('编辑功能（待实现）') }
async function deleteTerm(row: any) {
  try {
    await ElMessageBox.confirm('确定删除此术语？', '确认', { type: 'warning' })
    await terminologyApi.deleteEntry(row.id)
    ElMessage.success('已删除'); loadTerms()
  } catch { /* cancelled */ }
}

function handleImport() { ElMessage.info('导入功能（待实现）') }
function handleExport() {
  if (!activeBase.value) return
  terminologyApi.exportTerms(activeBase.value).then(blob => {
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a'); a.href = url; a.download = 'terms.xlsx'; a.click()
    URL.revokeObjectURL(url)
  }).catch(() => ElMessage.error('导出失败'))
}

onMounted(loadBases)
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; }
.term-text { font-weight: 500; }
.target-term { display: flex; align-items: center; gap: 6px; margin-bottom: 2px; }
</style>
