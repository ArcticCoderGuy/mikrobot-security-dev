import axios, { AxiosResponse } from 'axios'
import toast from 'react-hot-toast'
import {
  ApiResponse,
  AccountInfo,
  Trade,
  Signal,
  SystemStatus,
  PerformanceMetrics,
  PaginatedResponse,
  UCellMetrics,
  EnterpriseMetrics,
} from '@/types'

// Create axios instance with default config for Django API integration
const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
  withCredentials: true,
})

// CSRF token handling for Django integration
const getCsrfToken = () => {
  const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.getAttribute('value') ||
                   document.cookie.match(/csrftoken=([^;]+)/)?.[1]
  return csrfToken
}

// Request interceptor for auth tokens
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error) => {
    const message = error.response?.data?.message || error.message || 'An error occurred'
    
    // Don't show toast for certain endpoints (like real-time updates)
    const skipToast = error.config?.url?.includes('/stream') || 
                     error.config?.url?.includes('/realtime')
    
    if (!skipToast && error.response?.status !== 401) {
      toast.error(`API Error: ${message}`)
    }
    
    return Promise.reject(error)
  }
)

// Account API
export const accountApi = {
  getInfo: (): Promise<ApiResponse<AccountInfo>> =>
    api.get('/account/info').then(res => res.data),
    
  getBalance: (): Promise<ApiResponse<{ balance: number; equity: number }>> =>
    api.get('/account/balance').then(res => res.data),
}

// Trades API  
export const tradesApi = {
  getAll: (params?: { status?: string; limit?: number }): Promise<PaginatedResponse<Trade>> =>
    api.get('/trades/', { params }).then(res => res.data),
    
  getById: (id: number): Promise<ApiResponse<Trade>> =>
    api.get(`/trades/${id}/`).then(res => res.data),
    
  create: (trade: Partial<Trade>): Promise<ApiResponse<Trade>> =>
    api.post('/trades/', trade).then(res => res.data),
    
  close: (id: number): Promise<ApiResponse<Trade>> =>
    api.post(`/trades/${id}/close/`).then(res => res.data),
    
  closeAll: (): Promise<ApiResponse<{ closed: number }>> =>
    api.post('/trades/close-all/').then(res => res.data),
}

// Signals API
export const signalsApi = {
  getAll: (params?: { status?: string; limit?: number }): Promise<PaginatedResponse<Signal>> =>
    api.get('/signals/', { params }).then(res => res.data),
    
  getById: (id: number): Promise<ApiResponse<Signal>> =>
    api.get(`/signals/${id}/`).then(res => res.data),
    
  approve: (id: number): Promise<ApiResponse<Signal>> =>
    api.post(`/signals/${id}/approve/`).then(res => res.data),
    
  reject: (id: number, reason?: string): Promise<ApiResponse<Signal>> =>
    api.post(`/signals/${id}/reject/`, { reason }).then(res => res.data),
    
  execute: (id: number): Promise<ApiResponse<{ trade_id: number }>> =>
    api.post(`/signals/${id}/execute/`).then(res => res.data),
}

// System Status API
export const systemApi = {
  getStatus: (): Promise<ApiResponse<SystemStatus>> =>
    api.get('/system/status/').then(res => res.data),
    
  getHealth: (): Promise<ApiResponse<{ healthy: boolean; checks: Record<string, boolean> }>> =>
    api.get('/system/health/').then(res => res.data),
    
  restart: (service: string): Promise<ApiResponse<{ message: string }>> =>
    api.post(`/system/restart/${service}/`).then(res => res.data),
}

// Performance Analytics API
export const analyticsApi = {
  getMetrics: (timeframe?: string): Promise<ApiResponse<PerformanceMetrics>> =>
    api.get('/analytics/metrics/', { params: { timeframe } }).then(res => res.data),
    
  getDailyPnL: (days?: number): Promise<ApiResponse<Array<{ date: string; pnl: number }>>> =>
    api.get('/analytics/daily-pnl/', { params: { days } }).then(res => res.data),
    
  getDrawdownChart: (): Promise<ApiResponse<Array<{ date: string; drawdown: number }>>> =>
    api.get('/analytics/drawdown/').then(res => res.data),
}

// U-Cell Monitoring API (Session #8 Integration)
export const ucellApi = {
  getMetrics: (): Promise<ApiResponse<UCellMetrics[]>> =>
    api.get('/u-cell/metrics/').then(res => res.data),
    
  getProcessCapability: (cellId: number): Promise<ApiResponse<{ cpk: number; cp: number }>> =>
    api.get(`/u-cell/${cellId}/capability/`).then(res => res.data),
    
  getSixSigmaReport: (): Promise<ApiResponse<{ status: string; score: number }>> =>
    api.get('/u-cell/six-sigma-report/').then(res => res.data),
}

// Enterprise Strategy API (Session #8 Integration)
export const enterpriseApi = {
  getMetrics: (): Promise<ApiResponse<EnterpriseMetrics>> =>
    api.get('/enterprise/metrics/').then(res => res.data),
    
  getWeeklyGoals: (): Promise<ApiResponse<Record<string, any>>> =>
    api.get('/enterprise/weekly-goals/').then(res => res.data),
    
  updateSettings: (settings: any): Promise<ApiResponse<{ updated: boolean }>> =>
    api.put('/enterprise/settings/', settings).then(res => res.data),
}

// Settings API
export const settingsApi = {
  get: (): Promise<ApiResponse<any>> =>
    api.get('/settings/').then(res => res.data),
    
  update: (settings: any): Promise<ApiResponse<{ updated: boolean }>> =>
    api.put('/settings/', settings).then(res => res.data),
    
  getRiskSettings: (): Promise<ApiResponse<{ risk_percentage: number; max_risk: number }>> =>
    api.get('/settings/risk/').then(res => res.data),
    
  updateRiskSettings: (risk: { risk_percentage: number }): Promise<ApiResponse<{ updated: boolean }>> =>
    api.put('/settings/risk/', risk).then(res => res.data),
}

// Export the main api instance for custom requests
export default api