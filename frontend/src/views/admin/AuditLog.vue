<template>
  <div>
    <h3 style="margin-bottom: 20px">审计日志</h3>

    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" size="default">
        <el-form-item label="操作类型">
          <el-select v-model="actionFilter" placeholder="全部" clearable style="width: 140px">
            <el-option label="登录" value="login" />
            <el-option label="创建" value="create" />
            <el-option label="更新" value="update" />
            <el-option label="删除" value="delete" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始" end-placeholder="结束" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" style="margin-top: 16px">
      <el-table :data="logs" stripe size="small">
        <el-table-column prop="username" label="用户" width="120" />
        <el-table-column prop="action" label="操作" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.action }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="resource_type" label="资源类型" width="120" />
        <el-table-column prop="details" label="详情" min-width="250" show-overflow-tooltip />
        <el-table-column prop="ip_address" label="IP地址" width="140" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">{{ row.status === 'success' ? '成功' : '失败' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="160" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const actionFilter = ref('')
const dateRange = ref([])

const logs = [
  { username: 'admin', action: 'login', resource_type: 'auth', details: '管理员登录系统', ip_address: '192.168.1.100', status: 'success', created_at: '2026-06-04 10:00:00' },
  { username: 'zhangming', action: 'create', resource_type: 'translation_task', details: '创建翻译任务: 合资合同翻译', ip_address: '10.0.0.50', status: 'success', created_at: '2026-06-04 09:30:00' },
  { username: 'lihua', action: 'update', resource_type: 'translation_segment', details: '修改翻译片段 #45', ip_address: '10.0.0.51', status: 'success', created_at: '2026-06-04 09:15:00' },
  { username: 'wanglaw', action: 'delete', resource_type: 'term_entry', details: '删除术语: 不可抗力(旧版)', ip_address: '10.0.0.52', status: 'success', created_at: '2026-06-03 16:30:00' },
  { username: 'unknown', action: 'login', resource_type: 'auth', details: '登录失败: 密码错误', ip_address: '172.16.0.1', status: 'failure', created_at: '2026-06-03 15:00:00' }
]
</script>
