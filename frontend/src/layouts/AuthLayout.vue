<template>
  <div class="auth-layout">
    <div class="auth-card">
      <div class="auth-header">
        <div class="logo">
          <el-icon :size="36" color="#1a5fdc"><ScaleToOriginal /></el-icon>
          <h1>LexBridge AI</h1>
        </div>
        <p class="subtitle">多语种法律文书智能翻译与比对系统</p>
      </div>
      <router-view />
      <div class="auth-footer">
        <span>&copy; 2026 LexBridge AI. All rights reserved.</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
</script>

<style scoped lang="scss">
.auth-layout {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.auth-card {
  width: 100%;
  max-width: 440px;
  background: var(--lex-bg-card);
  border-radius: 12px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);

  .auth-header {
    text-align: center;
    margin-bottom: 32px;

    .logo {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 12px;
      h1 {
        font-size: 24px;
        font-weight: 700;
        color: #1e293b;
      }
    }
    .subtitle {
      font-size: 13px;
      color: #64748b;
      margin-top: 8px;
    }
  }

  .auth-footer {
    text-align: center;
    margin-top: 32px;
    font-size: 12px;
    color: #94a3b8;
  }
}
</style>
