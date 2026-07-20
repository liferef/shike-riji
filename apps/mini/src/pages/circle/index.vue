<template>
  <view class="page">
    <view class="section-title">我的圈子</view>

    <view v-if="!circles.length" class="muted" style="margin-bottom: 24rpx">
      还没有圈子。创建一个，邀请家人或朋友互相监督。
    </view>

    <view v-for="c in circles" :key="c.id" class="card-plain">
      <view class="habit-name">{{ c.name }}</view>
      <view class="habit-meta">邀请码 {{ c.invite_code }}</view>

      <view
        v-for="m in c.members"
        :key="m.user.id"
        class="habit-row"
      >
        <view>
          <view class="habit-name" style="font-size: 28rpx">{{ m.user.nickname }}</view>
          <view class="habit-meta">今日 {{ m.today_completed }}/{{ m.today_total }} · {{ m.role }}</view>
        </view>
        <view
          v-if="m.user.id !== meId"
          class="btn small"
          @click="nudge(c.id, m.user.id)"
        >
          催一下
        </view>
      </view>

      <view style="display:flex;gap:16rpx;margin-top:12rpx">
        <view class="btn ghost small" @click="copyCode(c.invite_code)">复制邀请码</view>
        <view class="btn ghost small" @click="showWeek(c.id)">近7日</view>
      </view>
    </view>

    <view class="section-title" style="margin-top: 28rpx">创建 / 加入</view>
    <input v-model="newName" class="input" placeholder="圈子名称，如：居家互督" />
    <view class="btn" style="margin-bottom: 20rpx" @click="createCircle">创建圈子</view>

    <input v-model="joinCode" class="input" placeholder="输入邀请码加入" />
    <view class="btn ghost" @click="joinCircle">加入圈子</view>

    <view v-if="weekText" class="card-plain" style="margin-top: 28rpx">
      <view class="section-title">近 7 日摘要</view>
      <text class="muted" style="white-space: pre-wrap">{{ weekText }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/api'
import { ensureLogin } from '../../utils/auth'
import type { Circle } from '../../utils/types'

type WeekOut = {
  circle_id: number
  days: string[]
  members: Array<{ id: number; nickname: string }>
  matrix: Record<string, { habit: { name: string }; users: Record<string, Record<string, { done: boolean; value: Record<string, unknown> }>> }>
}

const circles = ref<Circle[]>([])
const newName = ref('')
const joinCode = ref('')
const weekText = ref('')
const meId = ref(0)

async function load() {
  const user = await ensureLogin()
  meId.value = user.id
  circles.value = await request<Circle[]>('/circles')
}

async function createCircle() {
  if (!newName.value.trim()) {
    uni.showToast({ title: '请填写名称', icon: 'none' })
    return
  }
  await request('/circles', { method: 'POST', data: { name: newName.value.trim() } })
  newName.value = ''
  await load()
  uni.showToast({ title: '已创建', icon: 'success' })
}

async function joinCircle() {
  if (!joinCode.value.trim()) {
    uni.showToast({ title: '请填写邀请码', icon: 'none' })
    return
  }
  await request('/circles/join', { method: 'POST', data: { invite_code: joinCode.value.trim() } })
  joinCode.value = ''
  await load()
  uni.showToast({ title: '已加入', icon: 'success' })
}

function copyCode(code: string) {
  uni.setClipboardData({ data: code })
}

async function nudge(circleId: number, toUserId: number) {
  const res = await request<{ detail: string }>(`/circles/${circleId}/nudge`, {
    method: 'POST',
    data: { to_user_id: toUserId, message: '该打卡啦，互相监督！' },
  })
  uni.showToast({ title: res.detail || '已催促', icon: 'none' })
}

async function showWeek(circleId: number) {
  const week = await request<WeekOut>(`/circles/${circleId}/week`)
  const lines: string[] = []
  for (const habitId of Object.keys(week.matrix)) {
    const block = week.matrix[habitId]
    lines.push(`【${block.habit.name}】`)
    for (const member of week.members) {
      const days = week.days
        .map((d) => {
          const cell = block.users[String(member.id)]?.[d]
          if (!cell) return '·'
          return cell.done ? '✓' : '○'
        })
        .join(' ')
      lines.push(`${member.nickname}: ${days}`)
    }
    lines.push('')
  }
  weekText.value = lines.join('\n') || '该圈子暂无共享习惯。可在「我的」创建习惯时绑定圈子。'
}

onShow(() => {
  load().catch((e) => uni.showToast({ title: e.message || '加载失败', icon: 'none' }))
})
</script>
