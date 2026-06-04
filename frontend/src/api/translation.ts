import request from '@/utils/request'
import type { ApiResponse, PaginatedResponse, TranslationTask, TranslationSegment, CreateTranslationTask } from './types/common'

export const translationApi = {
  // Tasks
  createTask(data: CreateTranslationTask): Promise<ApiResponse<TranslationTask>> {
    return request.post('/translation/tasks', data)
  },

  getTasks(params?: any): Promise<ApiResponse<PaginatedResponse<TranslationTask>>> {
    return request.get('/translation/tasks', { params })
  },

  getTask(id: string): Promise<ApiResponse<TranslationTask>> {
    return request.get(`/translation/tasks/${id}`)
  },

  updateTask(id: string, data: Partial<TranslationTask>): Promise<ApiResponse<TranslationTask>> {
    return request.put(`/translation/tasks/${id}`, data)
  },

  deleteTask(id: string): Promise<ApiResponse<void>> {
    return request.delete(`/translation/tasks/${id}`)
  },

  executeTask(id: string, forceRetranslate = false): Promise<ApiResponse<any>> {
    return request.post(`/translation/tasks/${id}/execute`, { force_retranslate: forceRetranslate })
  },

  // Segments
  getSegments(taskId: string, params?: any): Promise<ApiResponse<PaginatedResponse<TranslationSegment>>> {
    return request.get(`/translation/tasks/${taskId}/segments`, { params })
  },

  updateSegment(id: string, data: Partial<TranslationSegment>): Promise<ApiResponse<TranslationSegment>> {
    return request.put(`/translation/segments/${id}`, data)
  },

  // Export
  exportTask(taskId: string, format = 'docx'): Promise<Blob> {
    return request.get(`/translation/tasks/${taskId}/export`, {
      params: { format },
      responseType: 'blob'
    })
  },

  // Translation Memory
  searchMemories(params: { source_lang: string; target_lang: string; query: string }): Promise<ApiResponse<any>> {
    return request.get('/translation/memories', { params })
  },

  // Languages
  getLanguages(): Promise<ApiResponse<Array<{ code: string; name: string }>>> {
    return request.get('/translation/languages')
  }
}
