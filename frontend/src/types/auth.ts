export interface User {
  id: number
  email: string
  displayName: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest extends LoginRequest {
  displayName: string
}

export interface AuthResponse {
  token: string
  user: User
}
