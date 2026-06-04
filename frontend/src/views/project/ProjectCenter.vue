<template>
  <div class="project-center">
    <div class="page-header flex-between">
      <div>
        <h2>项目管理中心</h2>
        <p class="subtitle">管理翻译与比对项目的全生命周期</p>
      </div>
      <el-button type="primary" @click="$router.push('/projects/create')">创建项目</el-button>
    </div>

    <!-- Filters -->
    <el-card shadow="never" class="filter-card" style="margin-top: 16px">
      <el-form :inline="true" size="default">
        <el-form-item label="状态">
          <el-select v-model="statusFilter" placeholder="全部" clearable style="width: 120px">
            <el-option label="进行中" value="active" />
            <el-option label="已完成" value="completed" />
            <el-option label="已暂停" value="paused" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-form-item>
        <el-form-item label="搜索">
          <el-input v-model="searchText" placeholder="项目名称" clearable style="width: 200px" />
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Project Cards -->
    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :xs="24" :sm="12" :lg="8" v-for="project in filteredProjects" :key="project.id">
        <el-card shadow="never" class="project-card" @click="$router.push(`/projects/${project.id}`)">
          <div class="project-header">
            <h4>{{ project.name }}</h4>
            <el-tag :type="statusTag(project.status)" size="small">{{ statusText(project.status) }}</el-tag>
          </div>
          <p class="project-desc text-secondary">{{ project.description || '暂无描述' }}</p>
          <div class="project-meta">
            <div class="meta-item">
              <el-icon><Document /></el-icon>
              <span>{{ project.source_lang }} → {{ project.target_lang }}</span>
            </div>
            <div class="meta-item">
              <el-icon><User /></el-icon>
              <span>{{ project.member_count || 5 }} 人</span>
            </div>
            <div class="meta-item" v-if="project.deadline">
              <el-icon><Clock /></el-icon>
              <span>{{ project.deadline }}</span>
            </div>
          </div>
          <div style="margin-top: 12px">
            <el-progress :percentage="project.progress_percentage || 0" :status="project.progress_percentage === 100 ? 'success' : undefined" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { projectApi } from '@/api/project'

const projects = ref<any[]>([])
const statusFilter = ref('')
const searchText = ref('')

const filteredProjects = computed(() => {
  let result = projects.value
  if (statusFilter.value) result = result.filter(p => p.status === statusFilter.value)
  if (searchText.value) result = result.filter(p => p.name.toLowerCase().includes(searchText.value.toLowerCase()))
  return result
})

function statusTag(s: string) {
  const m: Record<string, string> = { active: 'success', completed: 'info', paused: 'warning', archived: '' }
  return m[s] || 'info'
}
function statusText(s: string) {
  const m: Record<string, string> = { active: '进行中', completed: '已完成', paused: '已暂停', archived: '已归档' }
  return m[s] || s
}

onMounted(async () => {
  try {
    const res = await projectApi.getProjects()
    projects.value = res.data.items
  } catch {
    projects.value = [
      { id: '1', name: '中美合资企业合同翻译', description: '翻译并审核中美合资企业设立相关法律文件', source_lang: 'zh-CN', target_lang: 'en-US', status: 'active', progress_percentage: 68, member_count: 12, deadline: '2026-07-15' },
      { id: '2', name: '跨国知识产权诉讼文件', description: '专利侵权诉讼相关文件的翻译与比对', source_lang: 'en-US', target_lang: 'zh-CN', status: 'active', progress_percentage: 35, member_count: 8, deadline: '2026-08-01' },
      { id: '3', name: '日本子公司设立文件', description: '日本子公司设立所需全部法律文件的中日翻译', source_lang: 'zh-CN', target_lang: 'ja-JP', status: 'completed', progress_percentage: 100, member_count: 6, deadline: '2026-05-30' }
    ]
  }
})
</script>

<style scoped lang="scss">
.filter-card :deep(.el-card__body) { padding: 12px 20px; }
.project-card {
  cursor: pointer;
  transition: all 0.3s;
  &:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
  .project-header {
    display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;
    h4 { font-size: 15px; font-weight: 600; margin: 0 }
  }
  .project-desc { font-size: 13px; margin-bottom: 12px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .project-meta {
    display: flex; flex-wrap: wrap; gap: 12px; font-size: 12px; color: var(--lex-text-secondary);
    .meta-item { display: flex; align-items: center; gap: 4px; }
  }
}
</style>
