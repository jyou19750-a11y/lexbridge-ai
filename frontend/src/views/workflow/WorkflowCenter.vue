<template>
  <div class="workflow-center">
    <div class="page-header flex-between">
      <div>
        <h2>工作流中心</h2>
        <p class="subtitle">翻译审核流程管理</p>
      </div>
    </div>

    <el-tabs v-model="activeTab" style="margin-top: 16px">
      <el-tab-pane label="待我处理" name="pending">
        <el-card shadow="never">
          <el-table :data="pendingTasks" stripe>
            <el-table-column prop="target_name" label="任务" min-width="180" />
            <el-table-column prop="step_name" label="当前步骤" width="120" />
            <el-table-column prop="type" label="类型" width="80">
              <template #default="{ row }">
                <el-tag size="small">{{ row.type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="截止时间" width="160">
              <template #default="{ row }">{{ row.deadline }}</template>
            </el-table-column>
            <el-table-column label="操作" width="200">
              <template #default="{ row }">
                <el-button size="small" type="primary" @click="approveTask(row)">通过</el-button>
                <el-button size="small" type="danger" @click="rejectTask(row)">驳回</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="全部流程" name="all">
        <el-card shadow="never">
          <el-table :data="allInstances" stripe>
            <el-table-column prop="target_name" label="任务" min-width="180" />
            <el-table-column label="进度" min-width="250">
              <template #default="{ row }">
                <el-steps :active="row.current_step" align-center size="small">
                  <el-step v-for="(s, i) in row.steps" :key="i" :title="s" />
                </el-steps>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'active' ? 'warning' : 'success'" size="small">{{ row.status === 'active' ? '进行中' : '已完成' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="current_step_name" label="当前步骤" width="100" />
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button text type="primary" size="small" @click="$router.push(`/workflow/${row.id}`)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="流程定义" name="definitions">
        <el-card shadow="never">
          <el-table :data="definitions" stripe>
            <el-table-column prop="name" label="流程名称" min-width="200" />
            <el-table-column prop="description" label="描述" min-width="200" />
            <el-table-column label="步骤数" width="80">
              <template #default="{ row }">{{ row.steps?.length || 0 }}</template>
            </el-table-column>
            <el-table-column label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'info'" size="small">{{ row.is_active ? '启用' : '禁用' }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const activeTab = ref('pending')

const pendingTasks = [
  { id: '1', target_name: '合资合同正文翻译', step_name: '一审', type: '翻译审核', deadline: '2026-06-06 18:00' },
  { id: '2', target_name: '章程条款比对报告', step_name: '终审', type: '比对审核', deadline: '2026-06-07 12:00' }
]

const allInstances = [
  { id: '1', target_name: '合资合同正文翻译', steps: ['翻译', '自检', '一审', '二审', '终审'], current_step: 2, status: 'active', current_step_name: '一审' },
  { id: '2', target_name: '仲裁裁决书', steps: ['翻译', '审核', '终审'], current_step: 2, status: 'active', current_step_name: '审核' },
  { id: '3', target_name: '律师函', steps: ['翻译', '审核'], current_step: 2, status: 'completed', current_step_name: '审核' }
]

const definitions = [
  { id: '1', name: '标准翻译审核流程', description: '翻译→自检→一审→二审→终审，适用于重要法律文件', steps: [1,2,3,4,5], is_active: true },
  { id: '2', name: '快速审核流程', description: '翻译→审核，适用于简单文件', steps: [1,2], is_active: true }
]

function approveTask(row: any) {
  ElMessage.success(`已通过: ${row.target_name}`)
}

function rejectTask(row: any) {
  ElMessage.warning(`已驳回: ${row.target_name}`)
}
</script>

<style scoped lang="scss">
.card-title { font-size: 15px; font-weight: 600; }
</style>
