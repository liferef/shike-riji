<template>
  <view class="page">
    <view class="gap-banner">
      <view style="font-size: 34rpx; font-weight: 700">{{ user?.nickname || '未登录' }}</view>
      <view class="muted" style="color: rgba(255,255,255,0.85); margin-top: 8rpx">
        管理习惯、订阅提醒、生成 H5 登录码
      </view>
    </view>

    <view class="section-title">习惯列表</view>
    <view
      v-for="h in habits"
      :key="h.id"
      class="habit-row"
    >
      <view>
        <view class="habit-name" style="font-size:28rpx">{{ h.name }}</view>
        <view class="habit-meta">
          {{ typeLabel(h.habit_type) }}
          <text v-if="h.habit_type === 'count'"> · 目标 {{ h.target_count }}</text>
          <text v-if="h.circle_id"> · 圈子 #{{ h.circle_id }}</text>
          <text v-if="!h.is_active"> · 已停用</text>
        </view>
      </view>
      <view class="btn small ghost" @click="toggleActive(h)">
        {{ h.is_active ? '停用' : '启用' }}
      </view>
    </view>

    <view class="section-title" style="margin-top: 28rpx">新增习惯</view>
    <input v-model="form.name" class="input" placeholder="名称，如：喝水 / 睡觉时间" />
    <view style="display:flex;gap:12rpx;margin-bottom:16rpx">
      <view
        v-for="t in types"
        :key="t.value"
        class="btn small"
        :class="{ ghost: form.habit_type !== t.value }"
        @click="form.habit_type = t.value"
      >
        {{ t.label }}
      </view>
    </view>
    <input
      v-if="form.habit_type === 'count'"
      v-model.number="form.target_count"
      class="input"
      type="number"
      placeholder="目标次数，如 8"
    />
    <input
      v-model.number="form.circle_id"
      class="input"
      type="number"
      placeholder="可选：绑定圈子 ID（在圈子页查看）"
    />
    <view class="btn" @click="createHabit">添加</view>

    <view class="section-title" style="margin-top: 36rpx">提醒与 H5</view>
    <view class="btn" style="margin-bottom: 16rpx" @click="requestSubscribe">授权提醒（攒额度）</view>
    <view class="btn ghost" style="margin-bottom: 16rpx" @click="makeLoginCode">生成 H5 登录码</view>
    <view v-if="loginCode" class="muted">登录码：{{ loginCode }}（10 分钟有效，在 H5 页输入）</view>

    <!-- #ifdef H5 -->
    <view class="btn ghost" style="margin-top: 16rpx" @click="goH5Login">打开 H5 登录页</view>
    <!-- #endif -->
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/api'
import { ensureLogin, type User } from '../../utils/auth'
import type { Habit, HabitType } from '../../utils/types'

const user = ref<User | null>(null)
const habits = ref<Habit[]>([])
const loginCode = ref('')
const types = [
  { value: 'checkbox' as HabitType, label: '勾选' },
  { value: 'count' as HabitType, label: '计数' },
  { value: 'time' as HabitType, label: '时间' },
]
const form = reactive({
  name: '',
  habit_type: 'checkbox' as HabitType,
  target_count: 8,
  circle_id: undefined as number | undefined,
})

function typeLabel(t: HabitType) {
  return ({ checkbox: '勾选', count: '计数', time: '时间' } as const)[t]
}

async function load() {
  user.value = await ensureLogin()
  habits.value = await request<Habit[]>('/habits')
}

async function createHabit() {
  if (!form.name.trim()) {
    uni.showToast({ title: '请填写名称', icon: 'none' })
    return
  }
  const payload: Record<string, unknown> = {
    name: form.name.trim(),
    habit_type: form.habit_type,
    target_count: form.habit_type === 'count' ? Number(form.target_count) || 1 : 1,
  }
  if (form.circle_id) payload.circle_id = Number(form.circle_id)
  await request('/habits', { method: 'POST', data: payload })
  form.name = ''
  await load()
  uni.showToast({ title: '已添加', icon: 'success' })
}

async function toggleActive(h: Habit) {
  await request(`/habits/${h.id}`, { method: 'PATCH', data: { is_active: !h.is_active } })
  await load()
}

async function requestSubscribe() {
  // #ifdef MP-WEIXIN
  const tmplId = import.meta.env.VITE_SUBSCRIBE_TMPL_ID || ''
  if (!tmplId) {
    await request('/circles/subscribe', { method: 'POST', data: { count: 1 } })
    uni.showToast({ title: '已记本地额度（未配置模板ID）', icon: 'none' })
    return
  }
  uni.requestSubscribeMessage({
    tmplIds: [tmplId],
    success: async () => {
      await request('/circles/subscribe', {
        method: 'POST',
        data: { template_id: tmplId, count: 1 },
      })
      uni.showToast({ title: '授权成功', icon: 'success' })
    },
    fail: () => uni.showToast({ title: '授权取消', icon: 'none' }),
  })
  // #endif
  // #ifndef MP-WEIXIN
  await request('/circles/subscribe', { method: 'POST', data: { count: 1 } })
  uni.showToast({ title: 'H5 环境仅记账额度', icon: 'none' })
  // #endif
}

async function makeLoginCode() {
  const res = await request<{ code: string }>('/auth/login-code', { method: 'POST' })
  loginCode.value = res.code
  uni.setClipboardData({ data: res.code })
}

function goH5Login() {
  uni.navigateTo({ url: '/pages/h5-login/index' })
}

onShow(() => {
  load().catch((e) => uni.showToast({ title: e.message || '加载失败', icon: 'none' }))
})
</script>
