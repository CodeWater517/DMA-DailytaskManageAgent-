import { http, unwrap } from './http'
import type { AuthResponse, LoginRequest, RegisterRequest, User } from '@/types/auth'

export const authApi = {
  register(payload: RegisterRequest) {
    return unwrap<AuthResponse>(http.post('/auth/register', payload))
  },
  login(payload: LoginRequest) {
    return unwrap<AuthResponse>(http.post('/auth/login', payload))
  },
  me() {
    return unwrap<User>(http.get('/auth/me'))
  }
}
