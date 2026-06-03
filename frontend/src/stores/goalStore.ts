import { defineStore } from 'pinia'
import { goalApi } from '@/api/goalApi'
import type {
  LongTermGoal,
  LongTermGoalPayload,
  MidTermGoal,
  MidTermGoalPayload
} from '@/types/goal'

interface GoalState {
  longTermGoals: LongTermGoal[]
  midTermGoals: MidTermGoal[]
  loading: boolean
}

export const useGoalStore = defineStore('goals', {
  state: (): GoalState => ({
    longTermGoals: [],
    midTermGoals: [],
    loading: false
  }),
  getters: {
    activeLongTermGoals: (state) => state.longTermGoals.filter((goal) => goal.status === 'ACTIVE'),
    activeMidTermGoals: (state) => state.midTermGoals.filter((goal) => goal.status === 'ACTIVE')
  },
  actions: {
    async fetchAll() {
      this.loading = true
      try {
        const [longTermGoals, midTermGoals] = await Promise.all([
          goalApi.listLongTerm(),
          goalApi.listMidTerm()
        ])
        this.longTermGoals = longTermGoals
        this.midTermGoals = midTermGoals
      } finally {
        this.loading = false
      }
    },
    async saveLongTerm(payload: LongTermGoalPayload, id?: number) {
      if (id) {
        await goalApi.updateLongTerm(id, payload)
      } else {
        await goalApi.createLongTerm(payload)
      }
      await this.fetchAll()
    },
    async deleteLongTerm(id: number) {
      await goalApi.deleteLongTerm(id)
      await this.fetchAll()
    },
    async saveMidTerm(payload: MidTermGoalPayload, id?: number) {
      if (id) {
        await goalApi.updateMidTerm(id, payload)
      } else {
        await goalApi.createMidTerm(payload)
      }
      await this.fetchAll()
    },
    async deleteMidTerm(id: number) {
      await goalApi.deleteMidTerm(id)
      await this.fetchAll()
    }
  }
})
