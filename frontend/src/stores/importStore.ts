import { defineStore } from 'pinia'
import { importApi } from '@/api/importApi'
import type { ImportApplyResponse, ImportApplySelection, ImportJob } from '@/types/imports'

interface ImportState {
  currentJob: ImportJob | null
  applyResult: ImportApplyResponse | null
  loading: boolean
  applying: boolean
}

export const useImportStore = defineStore('imports', {
  state: (): ImportState => ({
    currentJob: null,
    applyResult: null,
    loading: false,
    applying: false
  }),
  actions: {
    async importFolder(folderPath: string) {
      this.loading = true
      this.applyResult = null
      try {
        this.currentJob = await importApi.importFolder(folderPath)
      } finally {
        this.loading = false
      }
    },
    async apply(selection: ImportApplySelection) {
      if (!this.currentJob) return
      this.applying = true
      try {
        this.applyResult = await importApi.apply(this.currentJob.id, selection)
        this.currentJob = this.applyResult.job
      } finally {
        this.applying = false
      }
    }
  }
})
