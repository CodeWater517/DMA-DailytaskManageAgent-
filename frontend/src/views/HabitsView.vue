<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Check, Plus } from '@element-plus/icons-vue'
import AppLayout from '@/components/AppLayout.vue'
import HabitContributionHeatmap from '@/components/HabitContributionHeatmap.vue'
import { useGoalStore } from '@/stores/goalStore'
import { useHabitStore } from '@/stores/habitStore'
import type { Habit, HabitPayload } from '@/types/habit'
import { formatRate, todayString } from '@/utils/date'

const goals = useGoalStore()
const habits = useHabitStore()
const selectedDate = ref(todayString())
const dialogVisible = ref(false)
const editingId = ref<number | undefined>()

const form = reactive<HabitPayload>({
  title: '',
  description: null,
  status: 'ACTIVE',
  color: '#2f80ed',
  sortOrder: 0,
  midTermGoalId: null
})

const todayRate = computed(() => {
  if (habits.todayTotalCount === 0) return 0
  return habits.todayCompletedCount / habits.todayTotalCount
})

onMounted(async () => {
  await Promise.all([goals.fetchAll(), refresh()])
})

watch(selectedDate, () => refresh())

async function refresh() {
  await Promise.all([
    habits.fetchAll(),
    habits.fetchToday(selectedDate.value),
    habits.fetchContributions(selectedDate.value, 120)
  ])
}

function openCreate() {
  editingId.value = undefined
  Object.assign(form, {
    title: '',
    description: null,
    status: 'ACTIVE',
    color: '#2f80ed',
    sortOrder: habits.habits.length * 10,
    midTermGoalId: null
  })
  dialogVisible.value = true
}

function openEdit(habit: Habit) {
  editingId.value = habit.id
  Object.assign(form, {
    title: habit.title,
    description: habit.description || null,
    status: habit.status,
    color: habit.color,
    sortOrder: habit.sortOrder,
    midTermGoalId: habit.midTermGoalId || null
  })
  dialogVisible.value = true
}

async function saveHabit() {
  if (!form.title.trim()) {
    ElMessage.warning('请输入固定任务标题')
    return
  }
  try {
    await habits.save({ ...form, description: form.description || null }, editingId.value)
    await refresh()
    dialogVisible.value = false
    ElMessage.success('已保存固定任务')
  } catch (error) {
    ElMessage.error((error as Error).message)
  }
}

async function toggleHabit(id: number, completed: boolean, note?: string | null) {
  try {
    await habits.toggle(id, selectedDate.value, completed, note || null)
  } catch (error) {
    ElMessage.error((error as Error).message)
  }
}

async function archiveHabit(habit: Habit) {
  try {
    await ElMessageBox.confirm(`归档固定任务「${habit.title}」？`, '确认归档', { type: 'warning' })
    await habits.archive(habit.id)
    await refresh()
    ElMessage.success('已归档')
  } catch (error) {
    if (error instanceof Error) ElMessage.error(error.message)
  }
}
</script>

<template>
  <AppLayout>
    <div class="page">
      <div class="page-header">
        <div>
          <h1 class="page-title">每日打卡</h1>
          <p class="page-subtitle">记录每天固定要完成的小任务，保持节奏。</p>
        </div>
        <div class="toolbar">
          <el-date-picker v-model="selectedDate" type="date" value-format="YYYY-MM-DD" :clearable="false" />
          <el-button type="primary" :icon="Plus" @click="openCreate">新建固定任务</el-button>
        </div>
      </div>

      <div class="metric-row" style="margin-bottom: 16px">
        <div class="metric">
          <div class="metric-label">今日打卡</div>
          <div class="metric-value">{{ habits.todayCompletedCount }}/{{ habits.todayTotalCount }}</div>
        </div>
        <div class="metric">
          <div class="metric-label">今日完成率</div>
          <div class="metric-value">{{ formatRate(todayRate) }}</div>
          <el-progress :percentage="Math.round(todayRate * 100)" />
        </div>
        <div class="metric">
          <div class="metric-label">打卡天数</div>
          <div class="metric-value">{{ habits.contributions?.summary.completedDays || 0 }}</div>
        </div>
      </div>

      <el-card shadow="never" style="margin-bottom: 16px">
        <template #header>贡献热力图</template>
        <HabitContributionHeatmap :days="habits.contributions?.days || []" />
      </el-card>

      <div class="suggestion-list">
        <el-card v-for="item in habits.today?.items || []" :key="item.id" shadow="never">
          <div class="habit-row">
            <el-checkbox
              :model-value="item.checkin.completed"
              @update:model-value="toggleHabit(item.id, Boolean($event), item.checkin.note)"
            >
              <span class="habit-title" :style="{ '--habit-color': item.color }">{{ item.title }}</span>
            </el-checkbox>
            <div class="toolbar">
              <el-tag type="success" effect="plain">连续 {{ item.streak }} 天</el-tag>
              <el-button size="small" @click="openEdit(item)">编辑</el-button>
              <el-button size="small" type="danger" plain @click="archiveHabit(item)">归档</el-button>
            </div>
          </div>
          <el-input
            :model-value="item.checkin.note || ''"
            placeholder="记录今天的打卡备注"
            maxlength="2000"
            style="margin-top: 10px"
            @change="toggleHabit(item.id, item.checkin.completed, String($event))"
          />
        </el-card>
        <el-card v-if="(habits.today?.items || []).length === 0" shadow="never">
          <el-empty description="还没有固定任务" />
        </el-card>
      </div>

      <el-dialog v-model="dialogVisible" :title="editingId ? '编辑固定任务' : '新建固定任务'" width="560px">
        <el-form label-position="top">
          <el-form-item label="标题">
            <el-input v-model="form.title" maxlength="160" />
          </el-form-item>
          <el-form-item label="关联中期目标">
            <el-select v-model="form.midTermGoalId" clearable filterable style="width: 100%">
              <el-option
                v-for="goal in goals.activeMidTermGoals"
                :key="goal.id"
                :label="goal.title"
                :value="goal.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="颜色">
            <el-color-picker v-model="form.color" />
          </el-form-item>
          <el-form-item label="排序">
            <el-input-number v-model="form.sortOrder" :step="10" />
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="form.description" type="textarea" :rows="3" maxlength="2000" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :icon="Check" @click="saveHabit">保存</el-button>
        </template>
      </el-dialog>
    </div>
  </AppLayout>
</template>
