import request from '@/utils/request'
import type { ApiResponse } from './types/common'

export const uploadApi = {
  uploadFile(file: File): Promise<ApiResponse<{ id: string; original_name: string; mime_type: string; file_size: number }>> {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/upload/file', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  uploadFiles(files: File[]): Promise<ApiResponse<any[]>> {
    const formData = new FormData()
    files.forEach(f => formData.append('files', f))
    return request.post('/upload/files', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  getFileInfo(id: string): Promise<ApiResponse<any>> {
    return request.get(`/upload/files/${id}`)
  },

  downloadFile(id: string): Promise<Blob> {
    return request.get(`/upload/files/${id}/download`, { responseType: 'blob' })
  },

  deleteFile(id: string): Promise<ApiResponse<void>> {
    return request.delete(`/upload/files/${id}`)
  }
}
