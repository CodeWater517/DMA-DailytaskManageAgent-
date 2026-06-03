import { http, unwrap } from './http'
import type {
  Habit,
  HabitCheckin,
  HabitContributionResponse,
  HabitPayload,
  HabitTodayResponse
} from '@/types/habit'

export const habitApi = {
  list() {
    return unwrap<Habit[]>(http.get('/habits'))
  },
  create(payload: HabitPayload) {
    return unwrap<Habit>(http.post('/habits', payload))
  },
  update(id: number, payload: HabitPayload) {
    return unwrap<Habit>(http.put(`/habits/${id}`, payload))
  },
  archive(id: number) {
    return unwrap<void>(http.delete(`/habits/${id}`))
  },
  today(date: string) {
    return unwrap<HabitTodayResponse>(http.get('/habits/today', { params: { date } }))
  },
  updateCheckin(id: number, date: string, completed: boolean, note?: string | null) {
    return unwrap<HabitCheckin>(
      http.patch(`/habits/${id}/checkins/${date}`, { completed, note })
    )
  },
  contributions(startDate: string, endDate: string) {
    return unwrap<HabitContributionResponse>(
      http.get('/habits/contributions', { params: { startDate, endDate } })
    )
  }
}
