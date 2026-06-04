import type { Router } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'

NProgress.configure({ showSpinner: false })

export function setupGuards(router: Router) {
  router.beforeEach(async (to, _from, next) => {
    NProgress.start()

    const authStore = useAuthStore()

    // Set page title
    document.title = to.meta.title ? `${to.meta.title} - LexBridge AI` : 'LexBridge AI'

    // Public routes
    const publicRoutes = ['/login', '/register', '/forgot-password', '/403', '/404']
    if (publicRoutes.includes(to.path)) {
      // Redirect to dashboard if already logged in
      if (authStore.isLoggedIn && to.path === '/login') {
        next('/dashboard')
        return
      }
      next()
      return
    }

    // Check auth
    if (to.meta.requiresAuth && !authStore.isLoggedIn) {
      next({ path: '/login', query: { redirect: to.fullPath } })
      return
    }

    // Check admin routes
    if (to.meta.requiresAdmin && !authStore.isAdmin) {
      next('/403')
      return
    }

    // Check permission
    const permission = to.meta.permission as string | undefined
    if (permission && !authStore.hasPermission(permission)) {
      next('/403')
      return
    }

    next()
  })

  router.afterEach(() => {
    NProgress.done()
  })
}
