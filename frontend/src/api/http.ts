import axios, { type AxiosResponse } from 'axios'
import type { ApiResponse } from '@/types/api'
import { getToken, clearToken } from '@/utils/token'

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 12000
})

http.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.message || error.message || '请求失败'
    if (error.response?.status === 401) {
      clearToken()
    }
    return Promise.reject(new Error(message))
  }
)

export async function unwrap<T>(request: Promise<AxiosResponse<ApiResponse<T>>>) {
  const response = await request
  return response.data.data
}
