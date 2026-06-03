<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import AppLayout from '@/components/AppLayout.vue'
import TaskList from '@/components/TaskList.vue'
import { useGoalStore } from '@/stores/goalStore'
import { useHabitStore } from '@/stores/habitStore'
import { useTaskStore } from '@/stores/taskStore'
import type { DailyTask, TaskPriority } from '@/types/task'
import { formatRate, todayString } from '@/utils/date'

const goals = useGoalStore()
const habits = useHabitStore()
const tasks = useTaskStore()
const route = useRoute()
const selectedDate = ref((route.query.date as string) || todayString())
const dialogVisible = ref(false)
const editingId = ref<number | undefined>()

const form = reactive({
  title: '',
  description: '',
  midTermGoalId: undefined as number | undefined,
  priority: 'MEDIUM' as TaskPriority
})

const completionRate = computed(() => {
  if (tasks.totalCount === 0) return 0
  return tasks.completedCount / tasks.totalCount
})

const latestSummary = computed(() => tasks.summary[tasks.summary.length - 1])

onMounted(async () => {
  await Promise.all([goals.fetchAll(), refresh()])
})

watch(selectedDate, () => refresh())

watch(
  () => route.query.date,
  (date) => {
    if (typeof date === 'string' && date !== selectedDate.value) {
      selectedDate.value = date
    }
  }
)

async function refresh() {
  await Promise.all([
    tasks.fetchByDate(selectedDate.value),
    tasks.fetchSummary(selectedDate.value),
    habits.fetchToday(selectedDate.value)
  ])
}

function openCreate() {
  editingId.value = undefined
  Object.assign(form, {
    title: '',
    description: '',
    midTermGoalId: undefined,
    priority: 'MEDIUM'
  })
  dialogVisible.value = true
}

function openEdit(task: DailyTask) {
  editingId.value = task.id
  Object.assign(form, {
    title: task.title,
    description: task.description || '',
    midTermGoalId: task.midTermGoalId || undefined,
    priority: task.priority
  })
  dialogVisible.value = true
}

async function saveTask() {
  if (!form.title.trim()) {
    ElMessage.warning('请输入任务标题')
    return
  }

  try {
    await tasks.save(
      {
        title: form.title,
        description: form.description || null,
        midTermGoalId: form.midTermGoalId || null,
        priority: form.priority,
        taskDate: selectedDate.value
      },
      editingId.value
    )
    dialogVisible.value = false
    ElMessage.success('已保存任务')
  } catch (error) {
    ElMessage.error((error as Error).message)
  }
}

async function toggleTask(task: DailyTask, completed: boolean) {
  try {
    await tasks.toggle(task, completed)
  } catch (error) {
    ElMessage.error((error as Error).message)
  }
}

async function deleteTask(task: DailyTask) {
  try {
    await ElMessageBox.confirm(`删除任务「${task.title}」？`, '确认删除', { type: 'warning' })
    await tasks.remove(task)
    ElMessage.success('已删除')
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
          <h1 class="page-title">今日计划</h1>
          <p class="page-subtitle">手动安排任务，记录每天的完成情况。</p>
        </div>
        <div class="toolbar">
          <el-date-picker v-model="selectedDate" type="date" value-format="YYYY-MM-DD" :clearable="false" />
          <el-button type="primary" :icon="Plus" @click="openCreate">新建任务</el-button>
        </div>
      </div>

      <div class="content-grid">
        <TaskList
          :tasks="tasks.tasks"
          :mid-term-goals="goals.midTermGoals"
          :loading="tasks.loading"
          @edit="openEdit"
          @delete="deleteTask"
          @toggle="toggleTask"
        />

        <aside>
          <div class="metric-row" style="grid-template-columns: 1fr">
            <div class="metric">
              <div class="metric-label">当日完成</div>
              <div class="metric-value">{{ tasks.completedCount }}/{{ tasks.totalCount }}</div>
            </div>
            <div class="metric">
              <div class="metric-label">完成率</div>
              <div class="metric-value">{{ formatRate(completionRate) }}</div>
              <el-progress :percentage="Math.round(completionRate * 100)" />
            </div>
            <div class="metric">
              <div class="metric-label">最近记录</div>
              <div class="metric-value">
                {{ latestSummary?.completedTasks || 0 }}/{{ latestSummary?.totalTasks || 0 }}
              </div>
            </div>
            <div class="metric">
              <div class="metric-label">固定打卡</div>
              <div class="metric-value">{{ habits.todayCompletedCount }}/{{ habits.todayTotalCount }}</div>
              <div v-if="habits.today?.items.length" class="mini-list">
                <div v-for="item in habits.today.items.slice(0, 4)" :key="item.id" class="mini-row">
                  <span>{{ item.title }}</span>
                  <el-tag size="small" :type="item.checkin.completed ? 'success' : 'info'">
                    {{ item.checkin.completed ? '已完成' : '待完成' }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
        </aside>
      </div>

      <el-dialog v-model="dialogVisible" :title="editingId ? '编辑任务' : '新建任务'" width="560px">
        <el-form label-position="top">
          <el-form-item label="任务标题">
            <el-input v-model="form.title" maxlength="200" />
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
          <el-form-item label="优先级">
            <el-segmented
              v-model="form.priority"
              :options="[
                { label: '低', value: 'LOW' },
                { label: '中', value: 'MEDIUM' },
                { label: '高', value: 'HIGH' }
              ]"
            />
          </el-form-item>
          <el-form-item label="备注">
            <el-input v-model="form.description" type="textarea" :rows="3" maxlength="2000" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveTask">保存</el-button>
        </template>
      </el-dialog>
    </div>
  </AppLayout>
</template>
