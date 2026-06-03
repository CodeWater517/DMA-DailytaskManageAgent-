import { defineStore } from 'pinia'
import { authApi } from '@/api/authApi'
import type { LoginRequest, RegisterRequest, User } from '@/types/auth'
import { clearToken, getToken, setToken } from '@/utils/token'

interface AuthState {
  token: string | null
  user: User | null
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    token: getToken(),
    user: null
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token)
  },
  actions: {
    async register(payload: RegisterRequest) {
      const response = await authApi.register(payload)
      this.setSession(response.token, response.user)
    },
    async login(payload: LoginRequest) {
      const response = await authApi.login(payload)
      this.setSession(response.token, response.user)
    },
    async loadMe() {
      if (!this.token) return
      this.user = await authApi.me()
    },
    setSession(token: string, user: User) {
      this.token = token
      this.user = user
      setToken(token)
    },
    logout() {
      this.token = null
      this.user = null
      clearToken()
    }
  }
})
