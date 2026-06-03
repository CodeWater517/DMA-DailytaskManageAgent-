<script setup lang="ts">
import { Delete, Edit } from '@element-plus/icons-vue'
import type { MidTermGoal } from '@/types/goal'
import type { DailyTask } from '@/types/task'

defineProps<{
  tasks: DailyTask[]
  midTermGoals: MidTermGoal[]
  loading?: boolean
}>()

const emit = defineEmits<{
  edit: [task: DailyTask]
  delete: [task: DailyTask]
  toggle: [task: DailyTask, completed: boolean]
}>()

function goalTitle(midTermGoals: MidTermGoal[], id?: number | null) {
  return midTermGoals.find((goal) => goal.id === id)?.title
}

function priorityType(priority: string): 'danger' | 'info' | 'warning' {
  if (priority === 'HIGH') return 'danger'
  if (priority === 'LOW') return 'info'
  return 'warning'
}

function onToggle(task: DailyTask, value: unknown) {
  emit('toggle', task, Boolean(value))
}
</script>

<template>
  <el-card shadow="never">
    <template #header>
      <div class="toolbar">
        <strong>任务列表</strong>
        <el-tag round>{{ tasks.length }} 项</el-tag>
      </div>
    </template>

    <el-empty v-if="!loading && tasks.length === 0" description="今天还没有任务" />

    <el-table v-else v-loading="loading" :data="tasks" style="width: 100%">
      <el-table-column width="64">
        <template #default="{ row }">
          <el-checkbox
            :model-value="row.completed"
            @change="(value: unknown) => onToggle(row, value)"
          />
        </template>
      </el-table-column>
      <el-table-column label="任务">
        <template #default="{ row }">
          <div class="task-title" :class="{ done: row.completed }">
            <span>{{ row.title }}</span>
          </div>
          <div v-if="row.description" class="muted">{{ row.description }}</div>
          <div class="task-meta">
            <el-tag :type="priorityType(row.priority)" size="small">{{ row.priority }}</el-tag>
            <el-tag v-if="goalTitle(midTermGoals, row.midTermGoalId)" size="small" effect="plain">
              {{ goalTitle(midTermGoals, row.midTermGoalId) }}
            </el-tag>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140" align="right">
        <template #default="{ row }">
          <el-button :icon="Edit" circle plain @click="emit('edit', row)" />
          <el-button :icon="Delete" circle plain type="danger" @click="emit('delete', row)" />
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>
