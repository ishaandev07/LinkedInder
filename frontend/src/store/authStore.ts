import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { authAPI } from '../utils/api'

export interface User {
  id: number
  email: string
  full_name: string
  role: 'candidate' | 'recruiter' | 'admin'
}

interface AuthState {
  token: string | null
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
  login: (email: string, password: string) => Promise<boolean>
  register: (email: string, password: string, fullName: string, role: string) => Promise<boolean>
  logout: () => void
  updateUser: (user: Partial<User>) => void
  setAuth: (token: string, user: User) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
      
      login: async (email: string, password: string) => {
        set({ isLoading: true, error: null })
        try {
          const response = await authAPI.login({ email, password })
          const user: User = {
            id: response.user_id,
            email: response.email,
            full_name: response.full_name,
            role: response.role,
          }
          set({
            token: response.access_token,
            user,
            isAuthenticated: true,
            isLoading: false,
          })
          return true
        } catch (err: any) {
          set({ 
            isLoading: false, 
            error: err.response?.data?.detail || 'Login failed' 
          })
          return false
        }
      },
      
      register: async (email: string, password: string, fullName: string, role: string) => {
        set({ isLoading: true, error: null })
        try {
          const response = await authAPI.register({ 
            email, 
            password, 
            full_name: fullName, 
            role 
          })
          const user: User = {
            id: response.user_id,
            email: response.email,
            full_name: response.full_name,
            role: response.role,
          }
          set({
            token: response.access_token,
            user,
            isAuthenticated: true,
            isLoading: false,
          })
          return true
        } catch (err: any) {
          set({ 
            isLoading: false, 
            error: err.response?.data?.detail || 'Registration failed' 
          })
          return false
        }
      },
      
      logout: () => {
        set({
          token: null,
          user: null,
          isAuthenticated: false,
          error: null,
        })
      },
      
      updateUser: (userData: Partial<User>) => {
        set((state) => ({
          user: state.user ? { ...state.user, ...userData } : null,
        }))
      },
      
      setAuth: (token: string, user: User) => {
        set({
          token,
          user,
          isAuthenticated: true,
        })
      },
    }),
    {
      name: 'jobtinder-auth-v2',
      partialize: (state) => ({ 
        token: state.token, 
        user: state.user, 
        isAuthenticated: state.isAuthenticated 
      }),
      onRehydrateStorage: () => (state) => {
        // Validate hydrated state - reset if invalid
        if (state && state.isAuthenticated && (!state.user || !state.token)) {
          state.token = null
          state.user = null
          state.isAuthenticated = false
        }
      },
    }
  )
)
