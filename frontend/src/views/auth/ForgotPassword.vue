<template>
  <div>
    <div class="text-center mb-4" style="margin-bottom: 24px">
      <h2 style="margin-bottom: 8px">忘记密码</h2>
      <p style="color: #64748b; font-size: 13px">请输入您的注册邮箱，我们将发送重置链接</p>
    </div>
    <el-form ref="formRef" :model="form" :rules="rules" size="large" @submit.prevent="handleSubmit">
      <el-form-item prop="email">
        <el-input v-model="form.email" placeholder="注册邮箱" prefix-icon="Message" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" native-type="submit" style="width: 100%">
          {{ loading ? '发送中...' : '发送重置链接' }}
        </el-button>
      </el-form-item>
      <div style="text-align: center">
        <router-link to="/login" style="font-size: 13px">返回登录</router-link>
      </div>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { authApi } from '@/api/auth'
import { ElMessage } from 'element-plus'

const formRef = ref()
const loading = ref(false)
const form = reactive({ email: '' })

const rules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    await authApi.forgotPassword(form.email)
    ElMessage.success('重置链接已发送至您的邮箱')
  } catch (e: any) {
    ElMessage.error(e.message || '发送失败')
  } finally {
    loading.value = false
  }
}
</script>
