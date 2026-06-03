import { http, unwrap } from './http'
import type { DailyTask } from '@/types/task'
import type { PlannerSuggestion, PlannerSuggestionResponse } from '@/types/planner'

export const plannerApi = {
  suggestions(planDate: string) {
    return unwrap<PlannerSuggestionResponse>(http.post('/planner/suggestions', { planDate }))
  },
  adopt(planDate: string, suggestions: PlannerSuggestion[]) {
    return unwrap<DailyTask[]>(http.post('/planner/suggestions/adopt', { planDate, suggestions }))
  }
}
