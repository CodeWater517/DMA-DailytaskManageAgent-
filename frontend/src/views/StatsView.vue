<script setup lang="ts">
import { computed, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import HabitContributionHeatmap from '@/components/HabitContributionHeatmap.vue'
import { useGoalStore } from '@/stores/goalStore'
import { useHabitStore } from '@/stores/habitStore'
import { useTaskStore } from '@/stores/taskStore'
import { formatRate, todayString } from '@/utils/date'

const goals = useGoalStore()
const tasks = useTaskStore()
const habits = useHabitStore()
const today = todayString()

const taskTotal = computed(() => tasks.summary.reduce((sum, item) => sum + item.totalTasks, 0))
const taskCompleted = computed(() => tasks.summary.reduce((sum, item) => sum + item.completedTasks, 0))
const taskRate = computed(() => (taskTotal.value === 0 ? 0 : taskCompleted.value / taskTotal.value))
const habitDays = computed(() => habits.contributions?.summary.completedDays || 0)

onMounted(async () => {
  await Promise.all([
    goals.fetchAll(),
    tasks.fetchSummary(today),
    habits.fetchAll(),
    habits.fetchToday(today),
    habits.fetchContributions(today, 120)
  ])
})
</script>

<template>
  <AppLayout>
    <div class="page">
      <div class="page-header">
        <div>
          <h1 class="page-title">统计概览</h1>
          <p class="page-subtitle">查看目标、任务和固定打卡的近期推进情况。</p>
        </div>
      </div>

      <div class="metric-row" style="margin-bottom: 16px">
        <div class="metric">
          <div class="metric-label">活跃长期目标</div>
          <div class="metric-value">{{ goals.activeLongTermGoals.length }}</div>
        </div>
        <div class="metric">
          <div class="metric-label">活跃中期目标</div>
          <div class="metric-value">{{ goals.activeMidTermGoals.length }}</div>
        </div>
        <div class="metric">
          <div class="metric-label">近 7 日任务完成率</div>
          <div class="metric-value">{{ formatRate(taskRate) }}</div>
        </div>
      </div>

      <div class="metric-row" style="margin-bottom: 16px">
        <div class="metric">
          <div class="metric-label">今日固定打卡</div>
          <div class="metric-value">{{ habits.todayCompletedCount }}/{{ habits.todayTotalCount }}</div>
        </div>
        <div class="metric">
          <div class="metric-label">近期打卡天数</div>
          <div class="metric-value">{{ habitDays }}</div>
        </div>
        <div class="metric">
          <div class="metric-label">固定任务数量</div>
          <div class="metric-value">{{ habits.habits.length }}</div>
        </div>
      </div>

      <el-card shadow="never">
        <template #header>打卡热力图</template>
        <HabitContributionHeatmap :days="habits.contributions?.days || []" />
      </el-card>
    </div>
  </AppLayout>
</template>
