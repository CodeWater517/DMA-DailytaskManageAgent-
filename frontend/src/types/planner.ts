import type { TaskPriority } from './task'

export interface PlannerSuggestion {
  midTermGoalId?: number | null
  title: string
  description?: string | null
  priority: TaskPriority
}

export interface PlannerSuggestionResponse {
  planDate: string
  summary: string
  suggestions: PlannerSuggestion[]
}
