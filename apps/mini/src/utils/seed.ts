import { request } from './api'
import type { Habit } from './types'

const SEEDED_KEY = 'habit_seeded_v2'
const CLEANED_KEY = 'habit_cleaned_v1'

const DEFAULTS: Array<{ name: string; habit_type: string; target_count: number; sort_order: number }> = [
  { name: '睡觉时间', habit_type: 'time', target_count: 1, sort_order: 10 },
  { name: '喝水', habit_type: 'count', target_count: 8, sort_order: 20 },
  { name: '吃鱼油', habit_type: 'time', target_count: 1, sort_order: 30 },
  { name: '今日必做', habit_type: 'checkbox', target_count: 1, sort_order: 40 },
]

let seeding: Promise<void> | null = null

async function cleanupDuplicatesOnce() {
  if (uni.getStorageSync(CLEANED_KEY)) return
  try {
    await request('/habits/cleanup-duplicates', { method: 'POST' })
  } catch {
    // ignore
  }
  uni.setStorageSync(CLEANED_KEY, 1)
}

export async function seedDefaultHabitsIfNeeded() {
  if (seeding) return seeding
  seeding = (async () => {
    await cleanupDuplicatesOnce()
    if (uni.getStorageSync(SEEDED_KEY)) return
    const habits = await request<Habit[]>('/habits')
    const active = habits.filter((h) => h.is_active)
    if (active.length > 0) {
      uni.setStorageSync(SEEDED_KEY, 1)
      return
    }
    for (const item of DEFAULTS) {
      await request('/habits', { method: 'POST', data: item })
    }
    uni.setStorageSync(SEEDED_KEY, 1)
  })().finally(() => {
    seeding = null
  })
  return seeding
}
