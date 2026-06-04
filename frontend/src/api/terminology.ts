import request from '@/utils/request'
import type { ApiResponse, PaginatedResponse, TerminologyBase, TermEntry } from './types/common'

export const terminologyApi = {
  // Bases
  createBase(data: Partial<TerminologyBase>): Promise<ApiResponse<TerminologyBase>> {
    return request.post('/terminology/bases', data)
  },

  getBases(params?: any): Promise<ApiResponse<PaginatedResponse<TerminologyBase>>> {
    return request.get('/terminology/bases', { params })
  },

  getBase(id: string): Promise<ApiResponse<TerminologyBase>> {
    return request.get(`/terminology/bases/${id}`)
  },

  updateBase(id: string, data: Partial<TerminologyBase>): Promise<ApiResponse<TerminologyBase>> {
    return request.put(`/terminology/bases/${id}`, data)
  },

  deleteBase(id: string): Promise<ApiResponse<void>> {
    return request.delete(`/terminology/bases/${id}`)
  },

  // Entries
  getEntries(baseId: string, params?: any): Promise<ApiResponse<PaginatedResponse<TermEntry>>> {
    return request.get(`/terminology/bases/${baseId}/entries`, { params })
  },

  createEntry(data: Partial<TermEntry>): Promise<ApiResponse<TermEntry>> {
    return request.post('/terminology/entries', data)
  },

  updateEntry(id: string, data: Partial<TermEntry>): Promise<ApiResponse<TermEntry>> {
    return request.put(`/terminology/entries/${id}`, data)
  },

  deleteEntry(id: string): Promise<ApiResponse<void>> {
    return request.delete(`/terminology/entries/${id}`)
  },

  // Import/Export
  importTerms(baseId: string, file: File, mode: 'append' | 'replace' = 'append'): Promise<ApiResponse<any>> {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('base_id', baseId)
    formData.append('mode', mode)
    return request.post('/terminology/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  exportTerms(baseId: string): Promise<Blob> {
    return request.get(`/terminology/export/${baseId}`, { responseType: 'blob' })
  },

  // Search
  searchTerms(params: { q: string; base_id?: string; source_lang?: string; target_lang?: string }): Promise<ApiResponse<any>> {
    return request.get('/terminology/search', { params })
  },

  // Categories
  getCategories(baseId: string): Promise<ApiResponse<any[]>> {
    return request.get('/terminology/categories', { params: { base_id: baseId } })
  }
}
