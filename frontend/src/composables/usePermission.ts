import { useAuthStore } from '@/store/auth'

export function usePermission() {
  const authStore = useAuthStore()

  function can(permission: string): boolean {
    return authStore.hasPermission(permission)
  }

  function canAny(permissions: string[]): boolean {
    return authStore.hasAnyPermission(permissions)
  }

  function isRole(role: string): boolean {
    return authStore.hasRole(role)
  }

  function isAdmin(): boolean {
    return authStore.isAdmin
  }

  return { can, canAny, isRole, isAdmin }
}
