const TOKEN_KEY = 'habit_token'
const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000/api'

export function getToken(): string {
  return uni.getStorageSync(TOKEN_KEY) || ''
}

export function setToken(token: string) {
  uni.setStorageSync(TOKEN_KEY, token)
}

export function clearToken() {
  uni.removeStorageSync(TOKEN_KEY)
}

type RequestOptions = {
  method?: 'GET' | 'POST' | 'PATCH' | 'DELETE'
  data?: Record<string, unknown> | unknown
  auth?: boolean
}

export async function request<T = unknown>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', data, auth = true } = options
  const header: Record<string, string> = {
    'Content-Type': 'application/json',
  }
  if (auth) {
    const token = getToken()
    if (token) header.Authorization = `Bearer ${token}`
  }

  return new Promise((resolve, reject) => {
    uni.request({
      url: `${API_BASE}${path}`,
      method,
      data: data as Record<string, unknown>,
      header,
      success: (res) => {
        if (res.statusCode && res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data as T)
          return
        }
        const detail =
          typeof res.data === 'object' && res.data && 'detail' in (res.data as object)
            ? String((res.data as { detail: unknown }).detail)
            : `请求失败 ${res.statusCode}`
        if (res.statusCode === 401) {
          clearToken()
        }
        reject(new Error(detail))
      },
      fail: (err) => reject(new Error(err.errMsg || '网络错误')),
    })
  })
}

export { API_BASE }
