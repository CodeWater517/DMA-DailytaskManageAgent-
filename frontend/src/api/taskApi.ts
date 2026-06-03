import { http, unwrap } from './http'
import type { DailyCompletionSummary, DailyTask, DailyTaskPayload } from '@/types/task'

export const taskApi = {
  listByDate(date: string) {
    return unwrap<DailyTask[]>(http.get('/tasks', { params: { date } }))
  },
  summary(startDate: string, endDate: string) {
    return unwrap<DailyCompletionSummary[]>(
      http.get('/tasks/summary', { params: { startDate, endDate } })
    )
  },
  create(payload: DailyTaskPayload) {
    return unwrap<DailyTask>(http.post('/tasks', payload))
  },
  update(id: number, payload: DailyTaskPayload) {
    return unwrap<DailyTask>(http.put(`/tasks/${id}`, payload))
  },
  updateCompletion(id: number, completed: boolean) {
    return unwrap<DailyTask>(http.patch(`/tasks/${id}/completion`, { completed }))
  },
  delete(id: number) {
    return unwrap<void>(http.delete(`/tasks/${id}`))
  }
}
