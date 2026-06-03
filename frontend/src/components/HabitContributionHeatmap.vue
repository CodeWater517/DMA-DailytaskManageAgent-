<script setup lang="ts">
import type { HabitContributionDay } from '@/types/habit'

defineProps<{
  days: HabitContributionDay[]
}>()

function intensity(day: HabitContributionDay) {
  if (day.totalCount === 0 || day.completedCount === 0) return 0
  if (day.completionRate >= 1) return 4
  if (day.completionRate >= 0.66) return 3
  if (day.completionRate >= 0.33) return 2
  return 1
}
</script>

<template>
  <div class="heatmap">
    <el-tooltip
      v-for="day in days"
      :key="day.date"
      :content="`${day.date}: ${day.completedCount}/${day.totalCount}`"
      placement="top"
    >
      <span class="heatmap-cell" :class="`level-${intensity(day)}`" />
    </el-tooltip>
  </div>
</template>
