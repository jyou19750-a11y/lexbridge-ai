<template>
  <div>
    <div class="flex-between" style="margin-bottom: 20px">
      <h3>用户管理</h3>
      <el-button type="primary" size="small">添加用户</el-button>
    </div>

    <el-card shadow="never">
      <el-table :data="users" stripe>
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="full_name" label="姓名" width="100" />
        <el-table-column prop="email" label="邮箱" min-width="200" />
        <el-table-column label="角色" width="150">
          <template #default="{ row }">
            <el-tag v-for="r in row.roles" :key="r" size="small" style="margin: 2px">{{ r }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-switch v-model="row.is_active" active-color="#10b981" />
          </template>
        </el-table-column>
        <el-table-column prop="last_login" label="最后登录" width="160" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button text size="small" type="primary">编辑</el-button>
            <el-button text size="small" type="danger">禁用</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
const users = ref([
  { username: 'admin', full_name: '系统管理员', email: 'admin@lexbridge.ai', roles: ['super_admin'], is_active: true, last_login: '2026-06-04 10:00' },
  { username: 'zhangming', full_name: '张明', email: 'zhang@lawfirm.com', roles: ['project_manager'], is_active: true, last_login: '2026-06-04 09:30' },
  { username: 'lihua', full_name: '李华', email: 'li@lawfirm.com', roles: ['senior_translator'], is_active: true, last_login: '2026-06-03 16:00' },
  { username: 'wanglaw', full_name: '王律师', email: 'wang@lawfirm.com', roles: ['reviewer'], is_active: true, last_login: '2026-06-03 15:30' }
])
</script>
