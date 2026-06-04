<template>
  <div class="project-detail">
    <div class="page-header">
      <el-page-header @back="$router.back()" :content="project?.name || '项目详情'" />
    </div>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="16">
        <el-card shadow="never">
          <template #header><span class="card-title">项目概览</span></template>
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="语言对">{{ project?.source_lang }} → {{ project?.target_lang }}</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="statusTag(project?.status)" size="small">{{ project?.status }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="截止日期">{{ project?.deadline || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="进度">
              <el-progress :percentage="project?.progress_percentage || 0" :stroke-width="8" style="width: 200px" />
            </el-descriptions-item>
            <el-descriptions-item label="成员数">{{ project?.member_count || 0 }} 人</el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ project?.created_at }}</el-descriptions-item>
            <el-descriptions-item label="描述" :span="2">{{ project?.description }}</el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- Tasks -->
        <el-card shadow="never" style="margin-top: 16px">
          <template #header><span class="card-title">项目任务</span></template>
          <el-table :data="tasks" size="small">
            <el-table-column prop="name" label="任务名称" min-width="180" />
            <el-table-column prop="type" label="类型" width="80" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'completed' ? 'success' : 'warning'" size="small">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="进度" width="120">
              <template #default="{ row }"><el-progress :percentage="row.progress" /></template>
            </el-table-column>
            <el-table-column prop="assignee" label="负责人" width="100" />
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="8">
        <!-- Members -->
        <el-card shadow="never">
          <template #header><span class="card-title">团队成员</span></template>
          <div v-for="m in members" :key="m.id" class="member-item">
            <el-avatar :size="32" icon="UserFilled" />
            <div>
              <div style="font-size: 14px; font-weight: 500">{{ m.full_name }}</div>
              <div style="font-size: 12px; color: var(--lex-text-secondary)">{{ m.role }}</div>
            </div>
          </div>
        </el-card>

        <!-- Workflow Status -->
        <el-card shadow="never" style="margin-top: 16px">
          <template #header><span class="card-title">工作流状态</span></template>
          <el-steps :active="currentStep" direction="vertical" size="small">
            <el-step v-for="s in workflowSteps" :key="s.order" :title="s.name" :description="s.assignee" :status="s.status" />
          </el-steps>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const project = ref<any>(null)
const tasks = ref<any[]>([])
const members = ref<any[]>([])
const workflowSteps = ref<any[]>([])
const currentStep = ref(2)

function statusTag(s: string) {
  const m: Record<string, string> = { active: 'success', completed: 'info', paused: 'warning', archived: '' }
  return m[s] || 'info'
}

onMounted(() => {
  project.value = {
    id: route.params.id, name: '中美合资企业合同翻译', description: '翻译并审核中美合资企业设立相关法律文件',
    source_lang: 'zh-CN', target_lang: 'en-US', status: 'active', progress_percentage: 68,
    member_count: 12, deadline: '2026-07-15', created_at: '2026-05-01'
  }
  tasks.value = [
    { name: '合资合同正文翻译', type: '翻译', status: 'completed', progress: 100, assignee: '张译' },
    { name: '附件A公司章程翻译', type: '翻译', status: 'processing', progress: 65, assignee: '李法' },
    { name: '中英版本比对审核', type: '比对', status: 'pending', progress: 0, assignee: '王审' },
    { name: '法律风险分析', type: '风险', status: 'pending', progress: 0, assignee: '赵律' }
  ]
  members.value = [
    { id: '1', full_name: '张明', role: '项目经理' }, { id: '2', full_name: '李华', role: '高级译员' },
    { id: '3', full_name: '王律师', role: '审核员' }, { id: '4', full_name: '赵法务', role: '译员' }
  ]
  workflowSteps.value = [
    { order: 1, name: '翻译', assignee: '张译', status: 'success' },
    { order: 2, name: '自检', assignee: '张译', status: 'success' },
    { order: 3, name: '一审', assignee: '王审', status: 'process' },
    { order: 4, name: '二审', assignee: '赵审', status: 'wait' },
    { order: 5, name: '终审', assignee: '项目经理', status: 'wait' }
  ]
})
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; }
.member-item {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 0; border-bottom: 1px solid var(--lex-border);
  &:last-child { border-bottom: none }
}
</style>
