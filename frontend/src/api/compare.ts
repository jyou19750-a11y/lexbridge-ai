import request from '@/utils/request'
import type { ApiResponse, PaginatedResponse, CompareTask, AlignmentPair, CompareIssue, CompareSummary } from './types/common'

export const compareApi = {
  // Tasks
  createTask(data: any): Promise<ApiResponse<CompareTask>> {
    return request.post('/compare/tasks', data)
  },

  getTasks(params?: any): Promise<ApiResponse<PaginatedResponse<CompareTask>>> {
    return request.get('/compare/tasks', { params })
  },

  getTask(id: string): Promise<ApiResponse<CompareTask>> {
    return request.get(`/compare/tasks/${id}`)
  },

  deleteTask(id: string): Promise<ApiResponse<void>> {
    return request.delete(`/compare/tasks/${id}`)
  },

  executeTask(id: string): Promise<ApiResponse<any>> {
    return request.post(`/compare/tasks/${id}/execute`)
  },

  // Alignment Pairs
  getPairs(taskId: string, params?: any): Promise<ApiResponse<PaginatedResponse<AlignmentPair>>> {
    return request.get(`/compare/tasks/${taskId}/pairs`, { params })
  },

  // Issues
  getIssues(taskId: string, params?: any): Promise<ApiResponse<{ summary: CompareSummary; items: CompareIssue[] }>> {
    return request.get(`/compare/tasks/${taskId}/issues`, { params })
  },

  updateIssue(id: string, data: any): Promise<ApiResponse<CompareIssue>> {
    return request.put(`/compare/issues/${id}`, data)
  },

  // Reports
  getReport(taskId: string, format = 'html'): Promise<Blob> {
    return request.get(`/compare/tasks/${taskId}/report`, {
      params: { format },
      responseType: 'blob'
    })
  },

  exportResult(taskId: string, format = 'docx'): Promise<Blob> {
    return request.get(`/compare/tasks/${taskId}/export`, {
      params: { format },
      responseType: 'blob'
    })
  }
}
