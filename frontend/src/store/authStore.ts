import { create } from 'zustand'

export interface User {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  role: string
  position: string
  current_status: string
  profile_photo: string | null
}

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  setAuth: (user: User, token: string) => void
  logout: () => void
  updateStatus: (status: string) => void
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: localStorage.getItem('access_token') || null,
  isAuthenticated: !!localStorage.getItem('access_token'),
  setAuth: (user, token) => {
    localStorage.setItem('access_token', token)
    set({ user, token, isAuthenticated: true })
  },
  logout: () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    set({ user: null, token: null, isAuthenticated: false })
  },
  updateStatus: (status) => set((state) => ({
    user: state.user ? { ...state.user, current_status: status } : null
  }))
}))
