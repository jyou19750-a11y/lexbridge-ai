<template>
  <el-container class="admin-layout">
    <el-aside width="220px" class="admin-sidebar">
      <div class="admin-logo">
        <router-link to="/admin" class="logo-link">
          <el-icon :size="20"><Setting /></el-icon>
          <span>管理后台</span>
        </router-link>
      </div>

      <el-menu
        :default-active="activeMenu"
        background-color="#0f172a"
        text-color="#94a3b8"
        active-text-color="#ffffff"
        router
      >
        <el-menu-item index="/admin">
          <el-icon><DataAnalysis /></el-icon>
          <span>仪表盘</span>
        </el-menu-item>
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/roles">
          <el-icon><Avatar /></el-icon>
          <span>角色管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/settings">
          <el-icon><Tools /></el-icon>
          <span>系统设置</span>
        </el-menu-item>
        <el-menu-item index="/admin/audit-logs">
          <el-icon><DocumentChecked /></el-icon>
          <span>审计日志</span>
        </el-menu-item>
      </el-menu>

      <div class="admin-sidebar-footer">
        <router-link to="/dashboard" class="back-link">
          <el-icon><Back /></el-icon>
          <span>返回主系统</span>
        </router-link>
      </div>
    </el-aside>

    <el-container>
      <el-header class="admin-header">
        <div class="header-left">
          <h3>{{ currentTitle }}</h3>
        </div>
        <div class="header-right">
          <span class="admin-badge">管理员: {{ authStore.username }}</span>
        </div>
      </el-header>

      <el-main class="admin-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/store/auth'

const route = useRoute()
const authStore = useAuthStore()

const activeMenu = computed(() => route.path)
const currentTitle = computed(() => (route.meta?.title as string) || '管理后台')
</script>

<style scoped lang="scss">
.admin-layout {
  height: 100vh;
}

.admin-sidebar {
  background: #0f172a;
  display: flex;
  flex-direction: column;

  .admin-logo {
    height: 60px;
    display: flex;
    align-items: center;
    padding: 0 20px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);

    .logo-link {
      display: flex;
      align-items: center;
      gap: 8px;
      color: white;
      font-size: 15px;
      font-weight: 600;
    }
  }

  .el-menu {
    flex: 1;
    border-right: none;
  }

  .admin-sidebar-footer {
    padding: 16px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);

    .back-link {
      display: flex;
      align-items: center;
      gap: 6px;
      color: #94a3b8;
      font-size: 13px;
      &:hover { color: #fff; }
    }
  }
}

.admin-header {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--lex-bg-card);
  border-bottom: 1px solid var(--lex-border);
  padding: 0 24px;

  .header-left h3 {
    font-size: 16px;
    font-weight: 600;
    color: var(--lex-text);
  }

  .admin-badge {
    background: #fef3c7;
    color: #b45309;
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
  }
}

.admin-main {
  background: var(--lex-bg);
  padding: 24px;
  overflow-y: auto;
}
</style>
