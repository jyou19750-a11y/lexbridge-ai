<template>
  <div>
    <div class="page-header">
      <el-page-header @back="$router.back()" :content="base?.name || '术语库详情'" />
    </div>

    <el-card shadow="never" style="margin-top: 16px">
      <template #header>
        <div class="flex-between">
          <span class="card-title">{{ base?.name }}</span>
          <el-button size="small" type="primary" @click="showAddTerm = true">添加术语</el-button>
        </div>
      </template>

      <el-descriptions v-if="base" :column="3" border size="small" style="margin-bottom: 20px">
        <el-descriptions-item label="源语言">{{ getLangName(base.source_lang) }}</el-descriptions-item>
        <el-descriptions-item label="条目数">{{ base.entry_count }}</el-descriptions-item>
        <el-descriptions-item label="公开">{{ base.is_public ? '是' : '否' }}</el-descriptions-item>
      </el-descriptions>

      <el-input v-model="searchText" placeholder="搜索术语..." clearable style="width: 300px; margin-bottom: 16px">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>

      <el-table :data="filteredTerms" stripe size="small">
        <el-table-column prop="source_term" label="源术语" width="180" />
        <el-table-column label="译文" min-width="300">
          <template #default="{ row }">
            <el-tag v-for="(v, k) in row.target_terms" :key="k" size="small" style="margin: 2px">
              {{ k }}: {{ v }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="domain" label="领域" width="100" />
        <el-table-column prop="definition" label="定义" min-width="200" show-overflow-tooltip />
        <el-table-column label="操作" width="120">
          <template #default>
            <el-button text size="small">编辑</el-button>
            <el-button text type="danger" size="small">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getLangName } from '@/utils/format'

const route = useRoute()
const baseId = route.params.baseId as string
const base = ref<any>(null)
const terms = ref<any[]>([])
const searchText = ref('')
const showAddTerm = ref(false)

const filteredTerms = computed(() => {
  if (!searchText.value) return terms.value
  const q = searchText.value.toLowerCase()
  return terms.value.filter((t: any) => t.source_term.toLowerCase().includes(q))
})

onMounted(() => {
  base.value = { id: baseId, name: '中国合同法术语库', source_lang: 'zh-CN', entry_count: 1520, is_public: false }
  terms.value = [
    { source_term: '不可抗力', target_terms: { 'en-US': 'Force Majeure' }, domain: '合同法', definition: '不能预见、不能避免并不能克服的客观情况' },
    { source_term: '违约金', target_terms: { 'en-US': 'Liquidated Damages' }, domain: '合同法', definition: '当事人约定一方违约时向对方支付的一定数额的金钱' },
    { source_term: '连带责任', target_terms: { 'en-US': 'Joint and Several Liability' }, domain: '合同法' },
    { source_term: '仲裁条款', target_terms: { 'en-US': 'Arbitration Clause' }, domain: '争议解决' },
    { source_term: '损害赔偿', target_terms: { 'en-US': 'Damages' }, domain: '合同法', definition: '因违约或侵权行为造成的损失的金钱补偿' }
  ]
})
</script>

<style scoped>
.card-title { font-size: 15px; font-weight: 600; }
</style>
