<template>
  <view class="page">
    <view class="gap-banner">
      <view style="font-size: 34rpx; font-weight: 700">H5 登录</view>
      <view class="muted" style="color: rgba(255,255,255,0.85); margin-top: 8rpx">
        在小程序「我的」生成登录码，粘贴到这里
      </view>
    </view>

    <input v-model="code" class="input" placeholder="6 位登录码" />
    <view class="btn" @click="exchange">登录</view>

    <view class="section-title" style="margin-top: 32rpx">也可以直接开发登录</view>
    <input v-model="nickname" class="input" placeholder="昵称" />
    <view class="btn ghost" @click="devLogin">开发登录</view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { request, setToken } from '../../utils/api'
import { setCachedUser, type User } from '../../utils/auth'

const code = ref('')
const nickname = ref('H5用户')

async function exchange() {
  if (!code.value.trim()) {
    uni.showToast({ title: '请输入登录码', icon: 'none' })
    return
  }
  const data = await request<{ access_token: string; user: User }>('/auth/login-code/exchange', {
    method: 'POST',
    auth: false,
    data: { code: code.value.trim() },
  })
  setToken(data.access_token)
  setCachedUser(data.user)
  uni.showToast({ title: '登录成功', icon: 'success' })
  setTimeout(() => uni.switchTab({ url: '/pages/today/index' }), 400)
}

async function devLogin() {
  const data = await request<{ access_token: string; user: User }>('/auth/dev-login', {
    method: 'POST',
    auth: false,
    data: { nickname: nickname.value || 'H5用户' },
  })
  setToken(data.access_token)
  setCachedUser(data.user)
  uni.switchTab({ url: '/pages/today/index' })
}
</script>
