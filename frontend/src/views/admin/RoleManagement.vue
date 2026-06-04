<template>
  <div>
    <div class="flex-between" style="margin-bottom: 20px">
      <h3>角色管理</h3>
      <el-button type="primary" size="small">创建角色</el-button>
    </div>

    <el-card shadow="never">
      <el-table :data="roles" stripe>
        <el-table-column prop="name" label="角色名称" width="150" />
        <el-table-column prop="code" label="角色编码" width="150" />
        <el-table-column label="类型" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="row.is_system ? 'warning' : 'info'">{{ row.is_system ? '系统' : '自定义' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="权限数" width="80">
          <template #default="{ row }">{{ row.permission_count }}</template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="200" />
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button text size="small" type="primary" @click="editRole(row)">编辑</el-button>
            <el-button v-if="!row.is_system" text size="small" type="danger" @click="deleteRole(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Role Edit Dialog -->
    <el-dialog v-model="showEdit" title="编辑角色权限" width="600px">
      <el-form v-if="editingRole" label-width="100px">
        <el-form-item label="角色名称">
          <el-input v-model="editingRole.name" :disabled="editingRole.is_system" />
        </el-form-item>
        <el-form-item label="权限分配">
          <el-checkbox-group v-model="selectedPermissions">
            <div v-for="group in permissionGroups" :key="group.name" style="margin-bottom: 12px">
              <div style="font-weight: 600; margin-bottom: 4px; font-size: 13px">{{ group.name }}</div>
              <el-checkbox v-for="p in group.permissions" :key="p.code" :value="p.code" :label="p.name" />
            </div>
          </el-checkbox-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEdit = false">取消</el-button>
        <el-button type="primary" @click="saveRole">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'

const showEdit = ref(false)
const editingRole = ref<any>(null)
const selectedPermissions = ref<string[]>([])

const roles = ref([
  { id: '1', name: '超级管理员', code: 'super_admin', is_system: true, description: '系统全部权限', permission_count: 30 },
  { id: '2', name: '组织管理员', code: 'org_admin', is_system: true, description: '管理所属组织', permission_count: 25 },
  { id: '3', name: '高级译员', code: 'senior_translator', is_system: true, description: '翻译、审核、术语管理', permission_count: 15 },
  { id: '4', name: '译员', code: 'translator', is_system: true, description: '翻译任务执行', permission_count: 8 },
  { id: '5', name: '审核员', code: 'reviewer', is_system: true, description: '翻译审核', permission_count: 10 }
])

const permissionGroups = [
  { name: '翻译模块', permissions: [
    { code: 'translation:read', name: '查看' }, { code: 'translation:create', name: '创建' },
    { code: 'translation:update', name: '编辑' }, { code: 'translation:execute', name: '执行' }
  ]},
  { name: '比对模块', permissions: [
    { code: 'compare:read', name: '查看' }, { code: 'compare:create', name: '创建' }, { code: 'compare:execute', name: '执行' }
  ]},
  { name: '管理模块', permissions: [
    { code: 'admin:dashboard', name: '仪表盘' }, { code: 'admin:users:read', name: '用户管理' }
  ]}
]

function editRole(row: any) {
  editingRole.value = { ...row }
  selectedPermissions.value = []
  showEdit.value = true
}

function saveRole() {
  ElMessage.success('保存成功')
  showEdit.value = false
}

function deleteRole(row: any) {
  ElMessage.success('已删除')
}
</script>
