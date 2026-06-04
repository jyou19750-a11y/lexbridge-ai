import request from '@/utils/request'
import type { ApiResponse, PaginatedResponse, WorkflowDefinition, WorkflowInstance } from './types/common'

export const workflowApi = {
  // Definitions
  createDefinition(data: any): Promise<ApiResponse<WorkflowDefinition>> {
    return request.post('/workflow/definitions', data)
  },

  getDefinitions(params?: any): Promise<ApiResponse<PaginatedResponse<WorkflowDefinition>>> {
    return request.get('/workflow/definitions', { params })
  },

  updateDefinition(id: string, data: any): Promise<ApiResponse<WorkflowDefinition>> {
    return request.put(`/workflow/definitions/${id}`, data)
  },

  // Instances
  createInstance(data: any): Promise<ApiResponse<WorkflowInstance>> {
    return request.post('/workflow/instances', data)
  },

  getInstances(params?: any): Promise<ApiResponse<PaginatedResponse<WorkflowInstance>>> {
    return request.get('/workflow/instances', { params })
  },

  getInstance(id: string): Promise<ApiResponse<WorkflowInstance>> {
    return request.get(`/workflow/instances/${id}`)
  },

  // Actions
  approve(id: string, data?: { comment?: string; rating?: number }): Promise<ApiResponse<any>> {
    return request.post(`/workflow/instances/${id}/approve`, data)
  },

  reject(id: string, data: { comment: string; reject_reasons?: string[] }): Promise<ApiResponse<any>> {
    return request.post(`/workflow/instances/${id}/reject`, data)
  },

  // Logs
  getLogs(instanceId: string): Promise<ApiResponse<any[]>> {
    return request.get(`/workflow/instances/${instanceId}/logs`)
  }
}
