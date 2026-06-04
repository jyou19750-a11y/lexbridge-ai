import request from '@/utils/request'
import type { ApiResponse, PaginatedResponse, DashboardStats } from './types/common'

export const adminApi = {
  getDashboard(): Promise<ApiResponse<DashboardStats>> {
    return request.get('/admin/dashboard')
  },

  // Users
  getUsers(params?: any): Promise<ApiResponse<PaginatedResponse<any>>> {
    return request.get('/admin/users', { params })
  },

  updateUserStatus(userId: string, data: { is_active: boolean }): Promise<ApiResponse<any>> {
    return request.put(`/admin/users/${userId}/status`, data)
  },

  // Roles
  getRoles(): Promise<ApiResponse<any[]>> {
    return request.get('/admin/roles')
  },

  createRole(data: any): Promise<ApiResponse<any>> {
    return request.post('/admin/roles', data)
  },

  updateRole(id: string, data: any): Promise<ApiResponse<any>> {
    return request.put(`/admin/roles/${id}`, data)
  },

  deleteRole(id: string): Promise<ApiResponse<any>> {
    return request.delete(`/admin/roles/${id}`)
  },

  // Permissions
  getPermissions(): Promise<ApiResponse<any[]>> {
    return request.get('/admin/permissions')
  },

  // Audit Logs
  getAuditLogs(params?: any): Promise<ApiResponse<PaginatedResponse<any>>> {
    return request.get('/admin/audit-logs', { params })
  },

  // Statistics
  getStatistics(params?: any): Promise<ApiResponse<any>> {
    return request.get('/admin/statistics', { params })
  },

  // Settings
  getSettings(): Promise<ApiResponse<any>> {
    return request.get('/admin/settings')
  },

  updateSettings(data: any): Promise<ApiResponse<any>> {
    return request.put('/admin/settings', data)
  }
}
