import request from '@/utils/request'
import type { ApiResponse, PaginatedResponse, Project, ProjectMember } from './types/common'

export const projectApi = {
  // Projects
  createProject(data: any): Promise<ApiResponse<Project>> {
    return request.post('/projects', data)
  },

  getProjects(params?: any): Promise<ApiResponse<PaginatedResponse<Project>>> {
    return request.get('/projects', { params })
  },

  getProject(id: string): Promise<ApiResponse<Project>> {
    return request.get(`/projects/${id}`)
  },

  updateProject(id: string, data: Partial<Project>): Promise<ApiResponse<Project>> {
    return request.put(`/projects/${id}`, data)
  },

  deleteProject(id: string): Promise<ApiResponse<void>> {
    return request.delete(`/projects/${id}`)
  },

  // Members
  getMembers(projectId: string): Promise<ApiResponse<ProjectMember[]>> {
    return request.get(`/projects/${projectId}/members`)
  },

  addMember(projectId: string, data: { user_id: string; role: string }): Promise<ApiResponse<ProjectMember>> {
    return request.post(`/projects/${projectId}/members`, data)
  },

  removeMember(projectId: string, userId: string): Promise<ApiResponse<void>> {
    return request.delete(`/projects/${projectId}/members/${userId}`)
  },

  // Tasks & Stats
  getProjectTasks(projectId: string, params?: any): Promise<ApiResponse<any>> {
    return request.get(`/projects/${projectId}/tasks`, { params })
  },

  getProjectStatistics(projectId: string): Promise<ApiResponse<any>> {
    return request.get(`/projects/${projectId}/statistics`)
  },

  getProjectTimeline(projectId: string): Promise<ApiResponse<any[]>> {
    return request.get(`/projects/${projectId}/timeline`)
  }
}
