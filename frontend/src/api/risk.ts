import request from '@/utils/request'
import type { ApiResponse, PaginatedResponse, RiskAnalysis, RiskFinding } from './types/common'

export const riskApi = {
  // Analyses
  createAnalysis(data: any): Promise<ApiResponse<RiskAnalysis>> {
    return request.post('/risk/analyses', data)
  },

  getAnalyses(params?: any): Promise<ApiResponse<PaginatedResponse<RiskAnalysis>>> {
    return request.get('/risk/analyses', { params })
  },

  getAnalysis(id: string): Promise<ApiResponse<RiskAnalysis>> {
    return request.get(`/risk/analyses/${id}`)
  },

  executeAnalysis(id: string): Promise<ApiResponse<any>> {
    return request.post(`/risk/analyses/${id}/execute`)
  },

  // Findings
  getFindings(analysisId: string, params?: any): Promise<ApiResponse<{ risk_score: number; risk_level: string; findings: RiskFinding[]; category_breakdown: any }>> {
    return request.get(`/risk/analyses/${analysisId}/findings`, { params })
  },

  updateFinding(id: string, data: any): Promise<ApiResponse<RiskFinding>> {
    return request.put(`/risk/findings/${id}`, data)
  },

  // Rules
  getRules(params?: any): Promise<ApiResponse<PaginatedResponse<any>>> {
    return request.get('/risk/rules', { params })
  },

  createRule(data: any): Promise<ApiResponse<any>> {
    return request.post('/risk/rules', data)
  },

  updateRule(id: string, data: any): Promise<ApiResponse<any>> {
    return request.put(`/risk/rules/${id}`, data)
  },

  // Reports
  getReport(analysisId: string, format = 'pdf'): Promise<Blob> {
    return request.get(`/risk/analyses/${analysisId}/report`, {
      params: { format },
      responseType: 'blob'
    })
  }
}
