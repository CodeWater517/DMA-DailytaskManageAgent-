export type TaskPriority = 'LOW' | 'MEDIUM' | 'HIGH'

export interface DailyTask {
  id: number
  midTermGoalId?: number | null
  taskDate: string
  title: string
  description?: string | null
  priority: TaskPriority
  completed: boolean
  completedAt?: string | null
  createdAt: string
  updatedAt: string
}

export interface DailyTaskPayload {
  midTermGoalId?: number | null
  taskDate: string
  title: string
  description?: string | null
  priority: TaskPriority
}

export interface DailyCompletionSummary {
  date: string
  totalTasks: number
  completedTasks: number
  completionRate: number
}
