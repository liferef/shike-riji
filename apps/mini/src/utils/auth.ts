import { clearToken, getToken, request, setToken } from './api'

export type User = {
  id: number
  nickname: string
  avatar_url: string
  timezone: string
}

type TokenOut = {
  access_token: string
  user: User
}

const USER_KEY = 'habit_user'

export function getCachedUser(): User | null {
  const raw = uni.getStorageSync(USER_KEY)
  if (!raw) return null
  try {
    return typeof raw === 'string' ? JSON.parse(raw) : raw
  } catch {
    return null
  }
}

export function setCachedUser(user: User) {
  uni.setStorageSync(USER_KEY, user)
}

async function wxLogin(): Promise<User | null> {
  // #ifdef MP-WEIXIN
  try {
    const loginRes = await new Promise<UniApp.LoginRes>((resolve, reject) => {
      uni.login({
        provider: 'weixin',
        success: resolve,
        fail: reject,
      })
    })
    if (!loginRes.code) return null
    const data = await request<TokenOut>('/auth/wx-login', {
      method: 'POST',
      auth: false,
      data: { code: loginRes.code },
    })
    setToken(data.access_token)
    setCachedUser(data.user)
    return data.user
  } catch {
    return null
  }
  // #endif
  // #ifndef MP-WEIXIN
  return null
  // #endif
}

async function devLogin(nickname?: string): Promise<User> {
  const data = await request<TokenOut>('/auth/dev-login', {
    method: 'POST',
    auth: false,
    data: { nickname: nickname || `用户${Math.floor(Math.random() * 9000 + 1000)}` },
  })
  setToken(data.access_token)
  setCachedUser(data.user)
  return data.user
}

function goH5Login() {
  const pages = getCurrentPages()
  const cur = pages[pages.length - 1] as { route?: string } | undefined
  if (cur?.route?.includes('h5-login')) return
  uni.navigateTo({ url: '/pages/h5-login/index' })
}

export async function ensureLogin(): Promise<User> {
  if (getToken()) {
    try {
      const me = await request<User>('/auth/me')
      setCachedUser(me)
      return me
    } catch {
      clearToken()
    }
  }

  const wxUser = await wxLogin()
  if (wxUser) return wxUser

  // #ifdef H5
  // Prefer login-code on H5; fall back to dev login for local development.
  const allowDev = import.meta.env.DEV || import.meta.env.VITE_ALLOW_DEV_LOGIN === 'true'
  if (allowDev) {
    return devLogin()
  }
  goH5Login()
  throw new Error('请先使用登录码登录')
  // #endif

  // #ifndef H5
  return devLogin()
  // #endif
}

export async function logout() {
  clearToken()
  uni.removeStorageSync(USER_KEY)
}
