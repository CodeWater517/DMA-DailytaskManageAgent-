import type { GoalStatus } from './goal'

export interface Habit {
  id: number
  title: string
  description?: string | null
  status: GoalStatus
  color: string
  sortOrder: number
  midTermGoalId?: number | null
  createdAt: string
  updatedAt: string
}

export interface HabitPayload {
  title: string
  description?: string | null
  status: GoalStatus
  color: string
  sortOrder: number
  midTermGoalId?: number | null
}

export interface HabitCheckin {
  habitId: number
  date: string
  completed: boolean
  note?: string | null
  updatedAt?: string | null
}

export interface HabitTodayItem extends Habit {
  checkin: HabitCheckin
  streak: number
}

export interface HabitTodayResponse {
  date: string
  items: HabitTodayItem[]
}

export interface HabitContributionDay {
  date: string
  completedCount: number
  totalCount: number
  completionRate: number
}

export interface HabitContributionSummary {
  totalDays: number
  completedDays: number
  totalHabits: number
}

export interface HabitContributionResponse {
  summary: HabitContributionSummary
  days: HabitContributionDay[]
}
