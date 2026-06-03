<script setup lang="ts">
import type { PlannerSuggestion } from '@/types/planner'
import type { TaskPriority } from '@/types/task'

defineProps<{
  suggestions: PlannerSuggestion[]
  selected: number[]
}>()

const emit = defineEmits<{
  'update:selected': [value: number[]]
  change: [index: number, value: PlannerSuggestion]
}>()

function priorityType(priority?: string): 'danger' | 'info' | 'warning' {
  if (priority === 'HIGH') return 'danger'
  if (priority === 'LOW') return 'info'
  return 'warning'
}

function updateSelection(index: number, checked: boolean, selected: number[]) {
  const next = checked ? [...selected, index] : selected.filter((item) => item !== index)
  emit('update:selected', [...new Set(next)])
}

function onCheck(index: number, value: unknown, selected: number[]) {
  updateSelection(index, Boolean(value), selected)
}

function onPriorityChange(index: number, value: string | number | boolean, item: PlannerSuggestion) {
  emit('change', index, { ...item, priority: String(value) as TaskPriority })
}
</script>

<template>
  <div class="suggestion-list">
    <div v-for="(item, index) in suggestions" :key="index" class="suggestion-item">
      <el-checkbox
        :model-value="selected.includes(index)"
        @change="(checked: unknown) => onCheck(index, checked, selected)"
      />
      <div>
        <div class="toolbar" style="justify-content: space-between">
          <strong>{{ item.title }}</strong>
          <el-tag :type="priorityType(item.priority)" size="small">{{ item.priority }}</el-tag>
        </div>
        <p class="muted">{{ item.description }}</p>
        <el-input
          :model-value="item.title"
          maxlength="200"
          @input="(value: string) => emit('change', index, { ...item, title: value })"
        />
        <el-input
          :model-value="item.description || ''"
          style="margin-top: 8px"
          type="textarea"
          :rows="2"
          maxlength="2000"
          @input="(value: string) => emit('change', index, { ...item, description: value })"
        />
        <el-segmented
          :model-value="item.priority || 'MEDIUM'"
          style="margin-top: 8px"
          :options="[
            { label: '低', value: 'LOW' },
            { label: '中', value: 'MEDIUM' },
            { label: '高', value: 'HIGH' }
          ]"
          @change="(value: string | number | boolean) => onPriorityChange(index, value, item)"
        />
      </div>
    </div>
  </div>
</template>
