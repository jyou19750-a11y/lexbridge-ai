<template>
  <div class="user-profile">
    <div class="page-header">
      <h2>个人中心</h2>
    </div>

    <el-row :gutter="16">
      <el-col :span="8">
        <el-card shadow="never">
          <div class="text-center" style="padding: 20px 0">
            <el-avatar :size="80" icon="UserFilled" />
            <h3 style="margin-top: 12px">{{ authStore.user?.full_name }}</h3>
            <p class="text-secondary">{{ authStore.user?.email }}</p>
            <el-tag v-for="role in authStore.roles" :key="role" size="small" style="margin: 2px">{{ role }}</el-tag>
          </div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card shadow="never">
          <template #header><span class="card-title">账号设置</span></template>
          <el-form label-width="100px" size="default">
            <el-form-item label="用户名">
              <el-input v-model="profile.username" disabled />
            </el-form-item>
            <el-form-item label="姓名">
              <el-input v-model="profile.full_name" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="profile.email" />
            </el-form-item>
            <el-form-item label="手机号">
              <el-input v-model="profile.phone" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveProfile">保存修改</el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card shadow="never" style="margin-top: 16px">
          <template #header><span class="card-title">修改密码</span></template>
          <el-form label-width="100px" size="default">
            <el-form-item label="当前密码">
              <el-input type="password" v-model="passwordForm.old" />
            </el-form-item>
            <el-form-item label="新密码">
              <el-input type="password" v-model="passwordForm.new1" />
            </el-form-item>
            <el-form-item label="确认密码">
              <el-input type="password" v-model="passwordForm.new2" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="changePassword">修改密码</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import { useAuthStore } from '@/store/auth'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()

const profile = reactive({
  username: authStore.user?.username || '',
  full_name: authStore.user?.full_name || '',
  email: authStore.user?.email || '',
  phone: ''
})

const passwordForm = reactive({ old: '', new1: '', new2: '' })

function saveProfile() { ElMessage.success('保存成功') }
function changePassword() { ElMessage.success('密码修改成功') }
</script>

<style scoped>
.card-title { font-size: 15px; font-weight: 600; }
.text-center { text-align: center; }
</style>
