import { http, unwrap } from './http'
import type {
  LongTermGoal,
  LongTermGoalPayload,
  MidTermGoal,
  MidTermGoalPayload
} from '@/types/goal'

export const goalApi = {
  listLongTerm() {
    return unwrap<LongTermGoal[]>(http.get('/goals/long-term'))
  },
  createLongTerm(payload: LongTermGoalPayload) {
    return unwrap<LongTermGoal>(http.post('/goals/long-term', payload))
  },
  updateLongTerm(id: number, payload: LongTermGoalPayload) {
    return unwrap<LongTermGoal>(http.put(`/goals/long-term/${id}`, payload))
  },
  deleteLongTerm(id: number) {
    return unwrap<void>(http.delete(`/goals/long-term/${id}`))
  },
  listMidTerm() {
    return unwrap<MidTermGoal[]>(http.get('/goals/mid-term'))
  },
  createMidTerm(payload: MidTermGoalPayload) {
    return unwrap<MidTermGoal>(http.post('/goals/mid-term', payload))
  },
  updateMidTerm(id: number, payload: MidTermGoalPayload) {
    return unwrap<MidTermGoal>(http.put(`/goals/mid-term/${id}`, payload))
  },
  deleteMidTerm(id: number) {
    return unwrap<void>(http.delete(`/goals/mid-term/${id}`))
  }
}
