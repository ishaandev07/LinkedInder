import axios from 'axios'
import { useAuthStore } from '../store/authStore'

// @ts-ignore - Vite env typing
const API_URL = import.meta.env?.VITE_API_URL || '/api'

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth API
export const authAPI = {
  register: async (data: { email: string; password: string; full_name: string; role: string }) => {
    const response = await api.post('/auth/register', data)
    return response.data
  },
  
  login: async (data: { email: string; password: string }) => {
    const response = await api.post('/auth/login', data)
    return response.data
  },
  
  getMe: async () => {
    const response = await api.get('/auth/me')
    return response.data
  },
}

// Candidates API
export const candidatesAPI = {
  uploadCV: async (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post('/api/candidates/upload-cv', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  },
  
  getProfile: async () => {
    const response = await api.get('/api/candidates/profile')
    return response.data
  },
  
  updateProfile: async (data: Record<string, unknown>) => {
    const response = await api.put('/api/candidates/profile', data)
    return response.data
  },
  
  getMatchedJobs: async (params?: { min_score?: number; limit?: number; offset?: number }) => {
    const response = await api.get('/api/candidates/jobs', { params })
    return response.data
  },
  
  expressInterest: async (jobId: number, interested: boolean) => {
    const response = await api.post(`/api/candidates/jobs/${jobId}/interest`, null, {
      params: { interested },
    })
    return response.data
  },
  
  getCandidate: async (candidateId: number) => {
    const response = await api.get(`/api/candidates/${candidateId}`)
    return response.data
  },
}

// Jobs API
export const jobsAPI = {
  create: async (data: Record<string, unknown>) => {
    const response = await api.post('/api/jobs', data)
    return response.data
  },
  
  list: async (params?: { skip?: number; limit?: number; is_active?: boolean }) => {
    const response = await api.get('/api/jobs', { params })
    return response.data
  },
  
  getMyJobs: async (params?: { skip?: number; limit?: number }) => {
    const response = await api.get('/api/jobs/my-jobs', { params })
    return response.data
  },
  
  get: async (jobId: number) => {
    const response = await api.get(`/api/jobs/${jobId}`)
    return response.data
  },
  
  update: async (jobId: number, data: Record<string, unknown>) => {
    const response = await api.put(`/api/jobs/${jobId}`, data)
    return response.data
  },
  
  delete: async (jobId: number) => {
    const response = await api.delete(`/api/jobs/${jobId}`)
    return response.data
  },
  
  getRankedCandidates: async (
    jobId: number,
    params?: { min_score?: number; limit?: number; offset?: number; recalculate?: boolean }
  ) => {
    const response = await api.get(`/api/jobs/${jobId}/ranked-candidates`, { params })
    return response.data
  },
  
  calculateMatches: async (jobId: number) => {
    const response = await api.post(`/api/jobs/${jobId}/calculate-matches`)
    return response.data
  },
}

// Matching API
export const matchingAPI = {
  getMatches: async (params?: { job_id?: number; candidate_id?: number }) => {
    const response = await api.get('/api/matching', { params })
    return response.data
  },
  
  shortlist: async (matchId: number, shortlist: boolean) => {
    const response = await api.post(`/api/matching/${matchId}/shortlist`, null, {
      params: { shortlist },
    })
    return response.data
  },
  
  updateStatus: async (matchId: number, status: string) => {
    const response = await api.put(`/api/matching/${matchId}/status`, null, {
      params: { status },
    })
    return response.data
  },
}
