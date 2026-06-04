<template>
  <el-container class="default-layout">
    <!-- Sidebar -->
    <el-aside :width="sidebarWidth" class="sidebar-container">
      <div class="logo-section">
        <router-link to="/dashboard" class="logo-link">
          <el-icon :size="24" color="#1a5fdc"><ScaleToOriginal /></el-icon>
          <span v-show="!appStore.sidebarCollapsed" class="logo-text">LexBridge AI</span>
        </router-link>
      </div>

      <el-menu
        :default-active="activeMenu"
        :collapse="appStore.sidebarCollapsed"
        :collapse-transition="false"
        background-color="#1e293b"
        text-color="#cbd5e1"
        active-text-color="#ffffff"
        router
      >
        <template v-for="item in menuItems" :key="item.path">
          <el-sub-menu v-if="item.children && item.children.length" :index="item.path">
            <template #title>
              <el-icon><component :is="item.icon" /></el-icon>
              <span>{{ item.meta?.title || item.name }}</span>
            </template>
            <el-menu-item
              v-for="child in item.children"
              :key="child.path"
              :index="resolvePath(item.path, child.path)"
            >
              <span>{{ child.meta?.title || child.name }}</span>
            </el-menu-item>
          </el-sub-menu>

          <el-menu-item v-else :index="item.path">
            <el-icon><component :is="item.icon" /></el-icon>
            <template #title>{{ item.meta?.title || item.name }}</template>
          </el-menu-item>
        </template>
      </el-menu>

      <div class="sidebar-footer">
        <el-button
          text
          :icon="appStore.sidebarCollapsed ? 'Expand' : 'Fold'"
          @click="appStore.toggleSidebar()"
          style="color: #cbd5e1; width: 100%;"
        >
          <span v-show="!appStore.sidebarCollapsed">收起菜单</span>
        </el-button>
      </div>
    </el-aside>

    <!-- Main Content -->
    <el-container class="main-container">
      <el-header class="app-header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentTitle">{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <!-- Theme Toggle -->
          <el-button circle :icon="appStore.theme === 'dark' ? 'Sunny' : 'Moon'" @click="appStore.toggleTheme()" />

          <!-- Notifications -->
          <el-badge :value="notificationStore.unreadCount" :hidden="notificationStore.unreadCount === 0">
            <el-button circle icon="Bell" @click="showNotifications = true" />
          </el-badge>

          <!-- User Menu -->
          <el-dropdown trigger="click" @command="handleUserCommand">
            <div class="user-info">
              <el-avatar :size="32" icon="UserFilled" />
              <span class="username">{{ authStore.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon> 个人中心
                </el-dropdown-item>
                <el-dropdown-item v-if="authStore.isAdmin" command="admin" divided>
                  <el-icon><Setting /></el-icon> 管理后台
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon><SwitchButton /></el-icon> 退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="app-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { useAppStore } from '@/store/app'
import { useNotificationStore } from '@/store/notification'
import type { RouteRecordRaw } from 'vue-router'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const appStore = useAppStore()
const notificationStore = useNotificationStore()

const showNotifications = ref(false)
const showThemeMenu = ref(false)

const sidebarWidth = computed(() =>
  appStore.sidebarCollapsed ? '64px' : '240px'
)

const activeMenu = computed(() => {
  const { path } = route
  // Find the parent menu
  const segments = path.split('/')
  if (segments.length >= 2) {
    return '/' + segments[1]
  }
  return path
})

const currentTitle = computed(() => (route.meta?.title as string) || '')

// Generate menu from routes
const menuItems = computed(() => {
  const routes = router.options.routes
  const mainRoute = routes.find(r => r.path === '/' && r.children)
  if (!mainRoute?.children) return []

  return mainRoute.children
    .filter(r => !r.meta?.hidden && !r.meta?.requiresAdmin)
    .map(r => ({
      ...r,
      path: r.path.startsWith('/') ? r.path : `/${r.path}`,
      icon: r.meta?.icon || 'Menu'
    }))
})

function resolvePath(parent: string, child: string) {
  return `${parent}/${child}`.replace(/\/+/g, '/')
}

function handleUserCommand(command: string) {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'admin':
      router.push('/admin')
      break
    case 'logout':
      authStore.logout()
      router.push('/login')
      break
  }
}
</script>

<style scoped lang="scss">
.default-layout {
  height: 100vh;
}

.sidebar-container {
  background: #1e293b;
  height: 100vh;
  overflow-y: auto;
  overflow-x: hidden;
  transition: width 0.3s;
  display: flex;
  flex-direction: column;

  .logo-section {
    height: 60px;
    display: flex;
    align-items: center;
    padding: 0 16px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);

    .logo-link {
      display: flex;
      align-items: center;
      gap: 10px;
      color: white;
      .logo-text {
        font-size: 18px;
        font-weight: 700;
        white-space: nowrap;
      }
    }
  }

  .el-menu {
    flex: 1;
    border-right: none;
  }

  .sidebar-footer {
    padding: 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
  }
}

.main-container {
  flex-direction: column;
  height: 100vh;
}

.app-header {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--lex-bg-card);
  border-bottom: 1px solid var(--lex-border);
  padding: 0 24px;

  .header-left {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 12px;

    .user-info {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      padding: 4px 8px;
      border-radius: 6px;
      transition: background 0.2s;

      &:hover {
        background: var(--lex-bg);
      }

      .username {
        font-size: 14px;
        color: var(--lex-text);
      }
    }
  }
}

.app-main {
  background: var(--lex-bg);
  padding: 24px;
  overflow-y: auto;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
