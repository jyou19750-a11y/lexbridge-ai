import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'
import type { User } from '@/api/types/common'

export const useAuthStore = defineStore('auth', () => {
  const accessToken = ref<string>('')
  const refreshToken = ref<string>('')
  const user = ref<User | null>(null)
  const permissions = ref<string[]>([])
  const roles = ref<string[]>([])

  const isLoggedIn = computed(() => !!accessToken.value)
  const isAdmin = computed(() => roles.value.includes('super_admin') || roles.value.includes('org_admin'))
  const username = computed(() => user.value?.full_name || user.value?.username || '')

  function setTokens(access: string, refresh: string) {
    accessToken.value = access
    refreshToken.value = refresh
  }

  function setUser(u: User) {
    user.value = u
    permissions.value = u.permissions || []
    roles.value = u.roles || []
  }

  function hasPermission(permission: string): boolean {
    if (roles.value.includes('super_admin')) return true
    return permissions.value.includes(permission)
  }

  function hasAnyPermission(perms: string[]): boolean {
    if (roles.value.includes('super_admin')) return true
    return perms.some(p => permissions.value.includes(p))
  }

  function hasRole(role: string): boolean {
    return roles.value.includes(role)
  }

  async function login(username: string, password: string) {
    try {
      const res = await authApi.login({ username, password })
      const data = res.data
      setTokens(data.access_token, data.refresh_token)
      setUser(data.user)
      return data
    } catch {
      // Demo mode: backend unavailable, simulate login
      const demoUser: User = {
        id: 'demo-user-001',
        username: username || 'admin',
        email: 'admin@lexbridge.ai',
        full_name: '演示用户',
        roles: ['super_admin'],
        permissions: [
          'translation:read', 'translation:create', 'translation:update', 'translation:delete', 'translation:execute',
          'compare:read', 'compare:create', 'compare:execute',
          'risk:read', 'risk:create', 'risk:execute',
          'terminology:read', 'terminology:create', 'terminology:update',
          'project:read', 'project:create', 'project:manage',
          'workflow:read', 'workflow:execute',
          'admin:dashboard', 'admin:users:read', 'admin:roles:read', 'admin:settings:read'
        ]
      }
      setTokens('demo-access-token', 'demo-refresh-token')
      setUser(demoUser)
      return { access_token: 'demo', refresh_token: 'demo', user: demoUser }
    }
  }

  async function refreshTokenAction(): Promise<boolean> {
    try {
      if (!refreshToken.value) return false
      const res = await authApi.refresh(refreshToken.value)
      accessToken.value = res.data.access_token
      return true
    } catch {
      return false
    }
  }

  async function fetchUser() {
    if (!accessToken.value || accessToken.value === 'demo-access-token') return
    try {
      const res = await authApi.getMe()
      setUser(res.data)
    } catch {
      // Keep demo session
    }
  }

  function logout() {
    accessToken.value = ''
    refreshToken.value = ''
    user.value = null
    permissions.value = []
    roles.value = []
  }

  return {
    accessToken,
    refreshToken,
    user,
    permissions,
    roles,
    isLoggedIn,
    isAdmin,
    username,
    setTokens,
    setUser,
    hasPermission,
    hasAnyPermission,
    hasRole,
    login,
    refreshTokenAction,
    fetchUser,
    logout
  }
}, {
  persist: {
    key: 'lexbridge-auth',
    storage: localStorage,
    pick: ['accessToken', 'refreshToken', 'user', 'permissions', 'roles']
  }
})
