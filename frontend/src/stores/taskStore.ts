import { defineStore } from 'pinia'
import { taskApi } from '@/api/taskApi'
import type { DailyCompletionSummary, DailyTask, DailyTaskPayload } from '@/types/task'
import { addDays } from '@/utils/date'

interface TaskState {
  tasks: DailyTask[]
  summary: DailyCompletionSummary[]
  loading: boolean
}

export const useTaskStore = defineStore('tasks', {
  state: (): TaskState => ({
    tasks: [],
    summary: [],
    loading: false
  }),
  getters: {
    completedCount: (state) => state.tasks.filter((task) => task.completed).length,
    totalCount: (state) => state.tasks.length
  },
  actions: {
    async fetchByDate(date: string) {
      this.loading = true
      try {
        this.tasks = await taskApi.listByDate(date)
      } finally {
        this.loading = false
      }
    },
    async fetchSummary(endDate: string) {
      this.summary = await taskApi.summary(addDays(endDate, -6), endDate)
    },
    async save(payload: DailyTaskPayload, id?: number) {
      if (id) {
        await taskApi.update(id, payload)
      } else {
        await taskApi.create(payload)
      }
      await this.fetchByDate(payload.taskDate)
      await this.fetchSummary(payload.taskDate)
    },
    async toggle(task: DailyTask, completed: boolean) {
      await taskApi.updateCompletion(task.id, completed)
      await this.fetchByDate(task.taskDate)
      await this.fetchSummary(task.taskDate)
    },
    async remove(task: DailyTask) {
      await taskApi.delete(task.id)
      await this.fetchByDate(task.taskDate)
      await this.fetchSummary(task.taskDate)
    }
  }
})
