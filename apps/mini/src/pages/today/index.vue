<template>
  <view class="page">
    <view class="hero" :class="{ clear: gapCount === 0 && !!data }">
      <view class="date-nav">
        <view class="nav-btn" @click="shiftDay(-1)">‹</view>
        <picker mode="date" :value="selectedDate" :end="todayStr" @change="onPickDate">
          <view class="date-label">
            <text class="date-main">{{ displayDate }}</text>
            <text class="date-sub">{{ isToday ? '今天 · 点此选日期' : '历史日 · 点此选日期' }}</text>
          </view>
        </picker>
        <view class="nav-btn" :class="{ disabled: isToday }" @click="shiftDay(1)">›</view>
      </view>
      <view class="hero-title">
        <text v-if="!data">加载中…</text>
        <text v-else-if="gapCount > 0">还有 {{ gapCount }} 项待完成</text>
        <text v-else>这一天都记好了</text>
      </view>
      <view v-if="data" class="progress-track">
        <view class="progress-fill" :style="{ width: progressPct + '%' }" />
      </view>
      <view v-if="data" class="progress-meta">
        {{ doneCount }}/{{ data.items.length }} 完成
        <text v-if="note?.content"> · 有日记</text>
      </view>
    </view>

    <scroll-view v-if="data?.companions?.length" class="companion-scroll" scroll-x>
      <view v-for="c in data.companions" :key="c.user.id" class="companion-chip">
        <text class="chip-name">{{ c.user.nickname }}</text>
        <text class="chip-meta">{{ c.completed }}/{{ c.total }}</text>
      </view>
    </scroll-view>

    <view v-if="pendingItems.length" class="block">
      <view class="block-head">
        <text class="block-title">待完成</text>
        <text class="block-count">{{ pendingItems.length }}</text>
      </view>
      <view
        v-for="item in pendingItems"
        :key="item.habit.id"
        class="habit-card pending"
      >
        <view class="habit-main">
          <view class="habit-dot pending-dot" />
          <view>
            <view class="habit-name">{{ item.habit.name }}</view>
            <view class="habit-meta">{{ metaText(item) }}</view>
            <view v-if="item.habit.habit_type === 'count'" class="mini-bar">
              <view
                class="mini-fill"
                :style="{ width: countPct(item) + '%' }"
              />
            </view>
          </view>
        </view>
        <view class="habit-actions">
          <template v-if="item.habit.habit_type === 'checkbox'">
            <view class="btn primary" @click="onCheck(item)">勾选</view>
          </template>
          <template v-else-if="item.habit.habit_type === 'count'">
            <view class="btn ghost small" @click="onCount(item, -1)">−</view>
            <view class="btn primary small" @click="onCount(item, 1)">+</view>
          </template>
          <template v-else>
            <view class="btn primary" @click="onTime(item)">记现在</view>
          </template>
        </view>
      </view>
    </view>

    <view v-if="doneItems.length" class="block">
      <view class="block-head">
        <text class="block-title muted-title">已完成</text>
        <text class="block-count soft">{{ doneItems.length }}</text>
      </view>
      <view
        v-for="item in doneItems"
        :key="item.habit.id"
        class="habit-card done"
      >
        <view class="habit-main">
          <view class="habit-dot done-dot">✓</view>
          <view>
            <view class="habit-name done-name">{{ item.habit.name }}</view>
            <view class="habit-meta">{{ metaText(item) }}</view>
          </view>
        </view>
        <view class="habit-actions">
          <template v-if="item.habit.habit_type === 'checkbox'">
            <view class="btn soft" @click="onCheck(item)">撤销</view>
          </template>
          <template v-else-if="item.habit.habit_type === 'count'">
            <view class="btn ghost small" @click="onCount(item, -1)">−</view>
            <view class="btn soft small" @click="onCount(item, 1)">+</view>
          </template>
          <template v-else>
            <view class="btn soft" @click="onTime(item)">改时间</view>
          </template>
        </view>
      </view>
    </view>

    <view v-if="data && !data.items.length" class="empty">还没有习惯，去「我的」添加吧</view>

    <view class="block diary">
      <view class="block-head">
        <text class="block-title">这一天的随记</text>
        <text class="block-count soft">日记</text>
      </view>
      <textarea
        v-model="noteDraft"
        class="diary-input"
        :maxlength="2000"
        auto-height
        placeholder="随便记点什么：今天发生了什么、心情、想留下的瞬间…"
        @blur="saveNote"
      />
      <view class="diary-foot">
        <view class="moods">
          <text
            v-for="m in moods"
            :key="m"
            class="mood"
            :class="{ on: noteMood === m }"
            @click="toggleMood(m)"
          >{{ m }}</text>
        </view>
        <view class="btn soft small" @click="saveNote">保存</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/api'
import { ensureLogin } from '../../utils/auth'
import { seedDefaultHabitsIfNeeded } from '../../utils/seed'
import type { DailyNote, TodayItem, TodayOut } from '../../utils/types'

const data = ref<TodayOut | null>(null)
const selectedDate = ref('')
const todayStr = ref('')
const note = ref<DailyNote | null>(null)
const noteDraft = ref('')
const noteMood = ref('')
const moods = ['平静', '开心', '充实', '疲惫', '低落']

const isToday = computed(() => selectedDate.value === todayStr.value)
const displayDate = computed(() => selectedDate.value || '—')
const pendingItems = computed(() => (data.value?.items || []).filter((i) => !i.done))
const doneItems = computed(() => (data.value?.items || []).filter((i) => i.done))
const gapCount = computed(() => pendingItems.value.length)
const doneCount = computed(() => doneItems.value.length)
const progressPct = computed(() => {
  const total = data.value?.items.length || 0
  if (!total) return 0
  return Math.round((doneCount.value / total) * 100)
})

function formatDate(d: Date) {
  const y = d.getFullYear()
  const m = `${d.getMonth() + 1}`.padStart(2, '0')
  const day = `${d.getDate()}`.padStart(2, '0')
  return `${y}-${m}-${day}`
}

function parseDate(s: string) {
  const [y, m, d] = s.split('-').map(Number)
  return new Date(y, m - 1, d)
}

async function load() {
  await ensureLogin()
  await seedDefaultHabitsIfNeeded()
  if (!todayStr.value) todayStr.value = formatDate(new Date())
  if (!selectedDate.value) selectedDate.value = todayStr.value
  data.value = await request<TodayOut>(`/today?day=${selectedDate.value}`)
  const n = await request<DailyNote | null>(`/notes?day=${selectedDate.value}`)
  note.value = n
  noteDraft.value = n?.content || ''
  noteMood.value = n?.mood || ''
}

function onPickDate(e: { detail: { value: string } }) {
  selectedDate.value = e.detail.value
  load().catch(showErr)
}

function shiftDay(delta: number) {
  if (!selectedDate.value) return
  const d = parseDate(selectedDate.value)
  d.setDate(d.getDate() + delta)
  const next = formatDate(d)
  if (next > todayStr.value) return
  selectedDate.value = next
  load().catch(showErr)
}

function metaText(item: TodayItem) {
  const h = item.habit
  const v = item.log?.value || {}
  if (h.habit_type === 'checkbox') return item.done ? '已勾选' : '待完成'
  if (h.habit_type === 'count') return `${Number(v.count || 0)} / ${h.target_count} 次`
  if (h.habit_type === 'time') return v.time ? `已记 ${v.time}` : '未记录时间'
  return ''
}

function countPct(item: TodayItem) {
  const c = Number(item.log?.value?.count || 0)
  const t = item.habit.target_count || 1
  return Math.min(100, Math.round((c / t) * 100))
}

async function onCheck(item: TodayItem) {
  await request(`/logs/${item.habit.id}`, {
    method: 'POST',
    data: { done: !item.done, local_date: selectedDate.value },
  })
  await load()
}

async function onCount(item: TodayItem, delta: number) {
  await request(`/logs/${item.habit.id}`, {
    method: 'POST',
    data: { delta, local_date: selectedDate.value },
  })
  await load()
}

async function onTime(item: TodayItem) {
  if (!item.done) {
    await request(`/logs/${item.habit.id}`, {
      method: 'POST',
      data: { local_date: selectedDate.value },
    })
    await load()
    return
  }
  uni.showModal({
    title: '修改时间',
    editable: true,
    placeholderText: '如 23:30',
    success: async (res) => {
      if (!res.confirm || !res.content) return
      await request(`/logs/${item.habit.id}`, {
        method: 'POST',
        data: { time: res.content.trim(), local_date: selectedDate.value },
      })
      await load()
    },
  })
}

function toggleMood(m: string) {
  noteMood.value = noteMood.value === m ? '' : m
  saveNote()
}

async function saveNote() {
  const saved = await request<DailyNote>('/notes', {
    method: 'PUT',
    data: {
      local_date: selectedDate.value,
      content: noteDraft.value,
      mood: noteMood.value,
    },
  })
  note.value = saved
  uni.showToast({ title: '已保存', icon: 'none', duration: 800 })
}

function showErr(e: Error) {
  uni.showToast({ title: e.message || '加载失败', icon: 'none' })
}

onShow(() => {
  load().catch(showErr)
})
</script>

<style scoped>
.hero {
  background: linear-gradient(145deg, #1f4d45 0%, #2a6b5c 55%, #3d7f6a 100%);
  color: #f4fffb;
  border-radius: 28rpx;
  padding: 28rpx 24rpx 24rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 16rpx 40rpx rgba(31, 77, 69, 0.22);
}
.hero.clear {
  background: linear-gradient(145deg, #24543a 0%, #3a7a52 100%);
}
.date-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18rpx;
}
.nav-btn {
  width: 64rpx;
  height: 64rpx;
  line-height: 60rpx;
  text-align: center;
  border-radius: 18rpx;
  background: rgba(255, 255, 255, 0.14);
  font-size: 40rpx;
}
.nav-btn.disabled {
  opacity: 0.35;
}
.date-label {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 360rpx;
}
.date-main {
  font-size: 34rpx;
  font-weight: 700;
  letter-spacing: 1rpx;
}
.date-sub {
  margin-top: 4rpx;
  font-size: 22rpx;
  opacity: 0.8;
}
.hero-title {
  font-size: 40rpx;
  font-weight: 700;
  margin-bottom: 18rpx;
}
.progress-track {
  height: 12rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.18);
  overflow: hidden;
}
.progress-fill {
  height: 100%;
  background: #c8f0d8;
  border-radius: 999rpx;
}
.progress-meta {
  margin-top: 12rpx;
  font-size: 22rpx;
  opacity: 0.85;
}
.companion-scroll {
  white-space: nowrap;
  margin-bottom: 12rpx;
}
.companion-chip {
  display: inline-flex;
  flex-direction: column;
  min-width: 160rpx;
  margin-right: 14rpx;
  padding: 16rpx 18rpx;
  border-radius: 18rpx;
  background: rgba(255, 255, 255, 0.72);
  border: 1rpx solid rgba(31, 77, 69, 0.08);
}
.chip-name {
  font-weight: 600;
  font-size: 26rpx;
}
.chip-meta {
  margin-top: 4rpx;
  font-size: 22rpx;
  color: #66756e;
}
.block {
  margin-top: 18rpx;
  margin-bottom: 8rpx;
}
.block-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 8rpx 4rpx 14rpx;
}
.block-title {
  font-size: 28rpx;
  font-weight: 700;
  color: #1d2b26;
}
.muted-title {
  color: #6a7871;
}
.block-count {
  min-width: 44rpx;
  height: 44rpx;
  line-height: 44rpx;
  text-align: center;
  border-radius: 999rpx;
  background: #e8f1ed;
  color: #1f4d45;
  font-size: 22rpx;
  font-weight: 700;
  padding: 0 12rpx;
}
.block-count.soft {
  background: #ecefeb;
  color: #6a7871;
}
.habit-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
  padding: 22rpx 20rpx;
  margin-bottom: 14rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 1rpx solid transparent;
}
.habit-card.pending {
  border-color: rgba(196, 98, 63, 0.28);
  background: linear-gradient(90deg, rgba(196, 98, 63, 0.08), rgba(255, 255, 255, 0.92) 36%);
  box-shadow: 0 8rpx 24rpx rgba(196, 98, 63, 0.06);
}
.habit-card.done {
  border-color: rgba(31, 77, 69, 0.08);
  background: rgba(243, 246, 244, 0.95);
  opacity: 0.92;
}
.habit-main {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  flex: 1;
  min-width: 0;
}
.habit-dot {
  width: 36rpx;
  height: 36rpx;
  border-radius: 999rpx;
  margin-top: 6rpx;
  flex-shrink: 0;
}
.pending-dot {
  border: 4rpx solid #c4623f;
  background: #fff;
}
.done-dot {
  background: #2a6b5c;
  color: #fff;
  font-size: 22rpx;
  line-height: 36rpx;
  text-align: center;
}
.habit-name {
  font-size: 30rpx;
  font-weight: 700;
  color: #1d2b26;
}
.done-name {
  color: #5d6b64;
  text-decoration: line-through;
  text-decoration-color: rgba(93, 107, 100, 0.45);
}
.habit-meta {
  margin-top: 6rpx;
  font-size: 22rpx;
  color: #6a7871;
}
.mini-bar {
  margin-top: 10rpx;
  width: 220rpx;
  height: 8rpx;
  border-radius: 999rpx;
  background: rgba(196, 98, 63, 0.12);
  overflow: hidden;
}
.mini-fill {
  height: 100%;
  background: #c4623f;
}
.habit-actions {
  display: flex;
  align-items: center;
  gap: 10rpx;
  flex-shrink: 0;
}
.btn {
  min-width: 120rpx;
  height: 64rpx;
  line-height: 64rpx;
  padding: 0 22rpx;
  border-radius: 16rpx;
  text-align: center;
  font-size: 26rpx;
}
.btn.primary {
  background: #1f4d45;
  color: #fff;
}
.btn.soft {
  background: #d9e5e0;
  color: #355850;
}
.btn.ghost {
  background: transparent;
  color: #1f4d45;
  border: 1rpx solid rgba(31, 77, 69, 0.28);
}
.btn.small {
  min-width: 64rpx;
  padding: 0 16rpx;
}
.diary {
  margin-top: 28rpx;
  padding: 8rpx 4rpx 32rpx;
}
.diary-input {
  width: 100%;
  min-height: 180rpx;
  box-sizing: border-box;
  padding: 22rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.9);
  border: 1rpx solid rgba(31, 77, 69, 0.12);
  font-size: 28rpx;
  line-height: 1.6;
  color: #24322c;
}
.diary-foot {
  margin-top: 14rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
}
.moods {
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx;
  flex: 1;
}
.mood {
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.75);
  color: #66756e;
  font-size: 22rpx;
  border: 1rpx solid rgba(31, 77, 69, 0.1);
}
.mood.on {
  background: #1f4d45;
  color: #fff;
  border-color: #1f4d45;
}
.empty {
  color: #6a7871;
  font-size: 26rpx;
  padding: 24rpx 8rpx;
}
</style>
