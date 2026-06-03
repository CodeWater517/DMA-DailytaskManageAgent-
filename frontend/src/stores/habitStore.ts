import { defineStore } from 'pinia'
import { habitApi } from '@/api/habitApi'
import type {
  Habit,
  HabitContributionResponse,
  HabitPayload,
  HabitTodayResponse
} from '@/types/habit'
import { addDays } from '@/utils/date'

interface HabitState {
  habits: Habit[]
  today: HabitTodayResponse | null
  contributions: HabitContributionResponse | null
  loading: boolean
}

export const useHabitStore = defineStore('habits', {
  state: (): HabitState => ({
    habits: [],
    today: null,
    contributions: null,
    loading: false
  }),
  getters: {
    todayCompletedCount: (state) =>
      state.today?.items.filter((item) => item.checkin.completed).length || 0,
    todayTotalCount: (state) => state.today?.items.length || 0
  },
  actions: {
    async fetchAll() {
      this.habits = await habitApi.list()
    },
    async fetchToday(date: string) {
      this.today = await habitApi.today(date)
    },
    async fetchContributions(endDate: string, days = 35) {
      this.contributions = await habitApi.contributions(addDays(endDate, -(days - 1)), endDate)
    },
    async save(payload: HabitPayload, id?: number) {
      if (id) {
        await habitApi.update(id, payload)
      } else {
        await habitApi.create(payload)
      }
      await this.fetchAll()
    },
    async archive(id: number) {
      await habitApi.archive(id)
      await this.fetchAll()
    },
    async toggle(id: number, date: string, completed: boolean, note?: string | null) {
      await habitApi.updateCheckin(id, date, completed, note)
      await this.fetchToday(date)
      await this.fetchContributions(date)
    }
  }
})
