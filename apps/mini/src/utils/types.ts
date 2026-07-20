export type HabitType = 'checkbox' | 'count' | 'time'

export type Habit = {
  id: number
  owner_id: number
  circle_id: number | null
  name: string
  habit_type: HabitType
  target_count: number
  sort_order: number
  active_days: number
  is_active: boolean
}

export type HabitLog = {
  id: number
  habit_id: number
  user_id: number
  local_date: string
  value: Record<string, unknown>
}

export type TodayItem = {
  habit: Habit
  log: HabitLog | null
  done: boolean
  gap: boolean
}

export type CompanionProgress = {
  user: { id: number; nickname: string; avatar_url: string; timezone: string }
  completed: number
  total: number
  rate: number
}

export type TodayOut = {
  date: string
  items: TodayItem[]
  gap_count: number
  companions: CompanionProgress[]
}

export type CircleMember = {
  user: { id: number; nickname: string; avatar_url: string; timezone: string }
  role: string
  today_completed: number
  today_total: number
}

export type Circle = {
  id: number
  name: string
  invite_code: string
  members: CircleMember[]
}

export type HabitWeekStat = {
  habit_id: number
  name: string
  type: HabitType
  active_days: number
  completed_days: number
  rate: number | null
  count_met_days?: number
  latest_time?: string
  latest_times?: string[]
}

export type WeeklyReport = {
  week_start: string
  week_end: string
  summary: {
    headline?: string
    completion_rate?: number
    completed_slots?: number
    total_slots?: number
    best_full_day_streak?: number
    habits?: HabitWeekStat[]
    count_highlights?: Array<Record<string, unknown>>
    late_sleep?: { habit: string; latest_time: string } | null
  }
}

export type DailyNote = {
  id: number
  local_date: string
  content: string
  mood: string
  updated_at?: string
}

export type CalendarDay = {
  date: string
  habit_total: number
  habit_done: number
  has_note: boolean
}
