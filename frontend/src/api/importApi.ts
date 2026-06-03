import { http, unwrap } from './http'
import type { ImportApplyResponse, ImportApplySelection, ImportJob } from '@/types/imports'

export const importApi = {
  importFolder(folderPath: string) {
    return unwrap<ImportJob>(http.post('/imports/folder', { folderPath }))
  },
  getJob(id: number) {
    return unwrap<ImportJob>(http.get(`/imports/${id}`))
  },
  apply(id: number, selection: ImportApplySelection) {
    return unwrap<ImportApplyResponse>(http.post(`/imports/${id}/apply`, selection))
  }
}
