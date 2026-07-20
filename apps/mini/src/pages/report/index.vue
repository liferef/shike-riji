<template>
  <view class="page">
    <view style="display:flex;gap:16rpx;margin-bottom:20rpx">
      <view class="btn" :class="{ ghost: which !== 'last' }" @click="switchWhich('last')">上周</view>
      <view class="btn" :class="{ ghost: which !== 'current' }" @click="switchWhich('current')">本周</view>
    </view>

    <view v-if="report" class="gap-banner">
      <view>{{ report.summary.headline || '周报' }}</view>
      <view class="muted" style="color: rgba(255,255,255,0.85); margin-top: 8rpx">
        {{ report.week_start }} ~ {{ report.week_end }}
      </view>
    </view>

    <view v-if="report" class="card-plain">
      <view class="habit-row">
        <text>完成率</text>
        <text style="font-weight:700">{{ pct(report.summary.completion_rate) }}</text>
      </view>
      <view class="habit-row">
        <text>完成槽位</text>
        <text>{{ report.summary.completed_slots }}/{{ report.summary.total_slots }}</text>
      </view>
      <view class="habit-row">
        <text>最长全勤</text>
        <text>{{ report.summary.best_full_day_streak || 0 }} 天</text>
      </view>
      <view v-if="report.summary.late_sleep" class="habit-row">
        <text>睡眠相关最晚</text>
        <text>{{ report.summary.late_sleep.latest_time }}</text>
      </view>
    </view>

    <view class="section-title">分项</view>
    <view
      v-for="h in report?.summary.habits || []"
      :key="String(h.habit_id)"
      class="habit-row"
    >
      <view>
        <view class="habit-name" style="font-size:28rpx">{{ h.name }}</view>
        <view class="habit-meta">
          {{ h.completed_days }}/{{ h.active_days }} 天
          <text v-if="h.latest_time"> · 最晚 {{ h.latest_time }}</text>
          <text v-if="h.count_met_days != null"> · 达标 {{ h.count_met_days }} 天</text>
        </view>
      </view>
      <text style="font-weight:600">{{ pct(h.rate) }}</text>
    </view>

    <view v-if="!report" class="muted">加载中…</view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/api'
import { ensureLogin } from '../../utils/auth'
import type { WeeklyReport } from '../../utils/types'

const which = ref<'last' | 'current'>('last')
const report = ref<WeeklyReport | null>(null)

function pct(v?: number | null) {
  if (v == null || Number.isNaN(v)) return '-'
  return `${Math.round(v * 100)}%`
}

async function load() {
  await ensureLogin()
  report.value = await request<WeeklyReport>(`/reports/weekly?which=${which.value}`)
}

async function switchWhich(w: 'last' | 'current') {
  which.value = w
  await load()
}

onShow(() => {
  load().catch((e) => uni.showToast({ title: e.message || '加载失败', icon: 'none' }))
})
</script>
