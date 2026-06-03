import type { TaskPriority } from './task'

export interface ImportLongTermGoalDraft {
  title: string
  description?: string | null
}

export interface ImportMidTermGoalDraft {
  title: string
  description?: string | null
  longTermGoalTitle?: string | null
}

export interface ImportDailyTaskDraft {
  title: string
  description?: string | null
  taskDate?: string | null
  priority: TaskPriority
}

export interface ImportHabitCheckinDraft {
  title: string
  date?: string | null
  completed: boolean
  note?: string | null
}

export interface ImportDraft {
  longTermGoals: ImportLongTermGoalDraft[]
  midTermGoals: ImportMidTermGoalDraft[]
  dailyTasks: ImportDailyTaskDraft[]
  habitCheckins: ImportHabitCheckinDraft[]
  warnings: string[]
}

export interface ImportJob {
  id: number
  folderPath: string
  status: 'DRAFT' | 'APPLIED' | 'FAILED'
  draft: ImportDraft
  warnings: string[]
  sourceFiles: Array<{ path: string; size: number; content?: string }>
  createdAt: string
  updatedAt: string
  appliedAt?: string | null
}

export interface ImportApplySelection {
  longTermGoals?: number[]
  midTermGoals?: number[]
  dailyTasks?: number[]
  habitCheckins?: number[]
}

export interface ImportApplyResponse {
  created: Record<'longTermGoals' | 'midTermGoals' | 'dailyTasks' | 'habitCheckins', number>
  job: ImportJob
}
