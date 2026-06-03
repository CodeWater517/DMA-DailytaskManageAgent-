export type GoalStatus = 'ACTIVE' | 'ARCHIVED'

export interface LongTermGoal {
  id: number
  title: string
  description?: string | null
  status: GoalStatus
  createdAt: string
  updatedAt: string
}

export interface LongTermGoalPayload {
  title: string
  description?: string | null
  status: GoalStatus
}

export interface MidTermGoal {
  id: number
  longTermGoalId?: number | null
  title: string
  description?: string | null
  status: GoalStatus
  startDate?: string | null
  targetDate?: string | null
  createdAt: string
  updatedAt: string
}

export interface MidTermGoalPayload {
  longTermGoalId?: number | null
  title: string
  description?: string | null
  status: GoalStatus
  startDate?: string | null
  targetDate?: string | null
}
