<template>
  <div class="login-page">
    <el-form ref="formRef" :model="form" :rules="rules" size="large" @submit.prevent="handleLogin">
      <el-form-item prop="username">
        <el-input
          v-model="form.username"
          placeholder="请输入用户名"
          prefix-icon="User"
          clearable
        />
      </el-form-item>

      <el-form-item prop="password">
        <el-input
          v-model="form.password"
          type="password"
          placeholder="请输入密码"
          prefix-icon="Lock"
          show-password
          @keyup.enter="handleLogin"
        />
      </el-form-item>

      <el-form-item>
        <div class="form-options">
          <el-checkbox v-model="form.remember_me">记住我</el-checkbox>
          <router-link to="/forgot-password" class="forgot-link">忘记密码？</router-link>
        </div>
      </el-form-item>

      <el-form-item>
        <el-button type="primary" :loading="loading" native-type="submit" style="width: 100%">
          {{ loading ? '登录中...' : '登 录' }}
        </el-button>
      </el-form-item>

      <div class="form-footer">
        <span>还没有账号？</span>
        <router-link to="/register">立即注册</router-link>
      </div>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const formRef = ref()
const loading = ref(false)

const form = reactive({
  username: '',
  password: '',
  remember_me: false
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

async function handleLogin() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await authStore.login(form.username, form.password)
    ElMessage.success('登录成功')
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  } catch (e: any) {
    ElMessage.error(e.message || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.login-page {
  .form-options {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;

    .forgot-link {
      font-size: 13px;
      color: var(--lex-primary);
    }
  }

  .form-footer {
    text-align: center;
    font-size: 13px;
    color: #64748b;

    a {
      color: var(--lex-primary);
      margin-left: 4px;
      font-weight: 500;
    }
  }
}
</style>
