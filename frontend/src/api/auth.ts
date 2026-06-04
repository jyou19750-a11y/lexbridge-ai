import request from '@/utils/request'
import type { ApiResponse, LoginRequest, LoginResponse, User } from './types/common'

export const authApi = {
  login(data: LoginRequest): Promise<ApiResponse<LoginResponse>> {
    return request.post('/auth/login', data)
  },

  register(data: {
    username: string
    email: string
    password: string
    full_name: string
    organization?: string
  }): Promise<ApiResponse<any>> {
    return request.post('/auth/register', data)
  },

  refresh(refreshToken: string): Promise<ApiResponse<{ access_token: string }>> {
    return request.post('/auth/refresh', { refresh_token: refreshToken })
  },

  logout(): Promise<ApiResponse<any>> {
    return request.post('/auth/logout')
  },

  getMe(): Promise<ApiResponse<User>> {
    return request.get('/auth/me')
  },

  forgotPassword(email: string): Promise<ApiResponse<any>> {
    return request.post('/auth/forgot-password', { email })
  },

  resetPassword(token: string, password: string): Promise<ApiResponse<any>> {
    return request.post('/auth/reset-password', { token, password })
  }
}
