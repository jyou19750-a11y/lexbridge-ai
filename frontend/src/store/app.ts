import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  const sidebarCollapsed = ref(false)
  const theme = ref<'light' | 'dark'>('light')
  const locale = ref('zh-CN')
  const loading = ref(false)

  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  function setTheme(t: 'light' | 'dark') {
    theme.value = t
    document.documentElement.setAttribute('data-theme', t)
    localStorage.setItem('lexbridge-theme', t)
  }

  function initTheme() {
    const saved = localStorage.getItem('lexbridge-theme') as 'light' | 'dark' | null
    if (saved) {
      setTheme(saved)
    }
  }

  function toggleTheme() {
    setTheme(theme.value === 'light' ? 'dark' : 'light')
  }

  function setLoading(val: boolean) {
    loading.value = val
  }

  return {
    sidebarCollapsed,
    theme,
    locale,
    loading,
    toggleSidebar,
    setTheme,
    initTheme,
    toggleTheme,
    setLoading
  }
}, {
  persist: {
    key: 'lexbridge-app',
    storage: localStorage,
    pick: ['sidebarCollapsed', 'theme', 'locale']
  }
})
