<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, Edit, Plus } from '@element-plus/icons-vue'
import AppLayout from '@/components/AppLayout.vue'
import { useGoalStore } from '@/stores/goalStore'
import type {
  GoalStatus,
  LongTermGoal,
  LongTermGoalPayload,
  MidTermGoal,
  MidTermGoalPayload
} from '@/types/goal'

const goals = useGoalStore()
const activeTab = ref('long')
const longDialogVisible = ref(false)
const midDialogVisible = ref(false)
const editingLongId = ref<number | undefined>()
const editingMidId = ref<number | undefined>()

const longForm = reactive<LongTermGoalPayload>({
  title: '',
  description: '',
  status: 'ACTIVE'
})

const midForm = reactive<MidTermGoalPayload>({
  longTermGoalId: undefined,
  title: '',
  description: '',
  status: 'ACTIVE',
  startDate: undefined,
  targetDate: undefined
})

onMounted(() => goals.fetchAll())

function resetLongForm() {
  editingLongId.value = undefined
  Object.assign(longForm, { title: '', description: '', status: 'ACTIVE' as GoalStatus })
}

function resetMidForm() {
  editingMidId.value = undefined
  Object.assign(midForm, {
    longTermGoalId: undefined,
    title: '',
    description: '',
    status: 'ACTIVE' as GoalStatus,
    startDate: undefined,
    targetDate: undefined
  })
}

function openLongCreate() {
  resetLongForm()
  longDialogVisible.value = true
}

function openLongEdit(goal: LongTermGoal) {
  editingLongId.value = goal.id
  Object.assign(longForm, {
    title: goal.title,
    description: goal.description || '',
    status: goal.status
  })
  longDialogVisible.value = true
}

function openMidCreate() {
  resetMidForm()
  midDialogVisible.value = true
}

function openMidEdit(goal: MidTermGoal) {
  editingMidId.value = goal.id
  Object.assign(midForm, {
    longTermGoalId: goal.longTermGoalId || undefined,
    title: goal.title,
    description: goal.description || '',
    status: goal.status,
    startDate: goal.startDate || undefined,
    targetDate: goal.targetDate || undefined
  })
  midDialogVisible.value = true
}

async function saveLong() {
  if (!longForm.title.trim()) {
    ElMessage.warning('请输入长期目标标题')
    return
  }
  try {
    await goals.saveLongTerm(
      {
        ...longForm,
        title: longForm.title.trim(),
        description: longForm.description || null
      },
      editingLongId.value
    )
    longDialogVisible.value = false
    ElMessage.success('已保存长期目标')
  } catch (error) {
    ElMessage.error((error as Error).message)
  }
}

async function saveMid() {
  if (!midForm.title.trim()) {
    ElMessage.warning('请输入中期目标标题')
    return
  }
  try {
    await goals.saveMidTerm(
      {
        ...midForm,
        title: midForm.title.trim(),
        description: midForm.description || null,
        longTermGoalId: midForm.longTermGoalId || null,
        startDate: midForm.startDate || null,
        targetDate: midForm.targetDate || null
      },
      editingMidId.value
    )
    midDialogVisible.value = false
    ElMessage.success('已保存中期目标')
  } catch (error) {
    ElMessage.error((error as Error).message)
  }
}

async function deleteLong(goal: LongTermGoal) {
  try {
    await ElMessageBox.confirm(`删除长期目标「${goal.title}」？`, '确认删除', { type: 'warning' })
    await goals.deleteLongTerm(goal.id)
    ElMessage.success('已删除')
  } catch (error) {
    if (error instanceof Error) ElMessage.error(error.message)
  }
}

async function deleteMid(goal: MidTermGoal) {
  try {
    await ElMessageBox.confirm(`删除中期目标「${goal.title}」？`, '确认删除', { type: 'warning' })
    await goals.deleteMidTerm(goal.id)
    ElMessage.success('已删除')
  } catch (error) {
    if (error instanceof Error) ElMessage.error(error.message)
  }
}

function longGoalTitle(id?: number | null) {
  return goals.longTermGoals.find((goal) => goal.id === id)?.title || '-'
}

function statusType(status: GoalStatus): 'success' | 'info' {
  return status === 'ACTIVE' ? 'success' : 'info'
}
</script>

<template>
  <AppLayout>
    <div class="page">
      <div class="page-header">
        <div>
          <h1 class="page-title">目标管理</h1>
          <p class="page-subtitle">用长期目标定方向，用中期目标承接阶段推进。</p>
        </div>
        <div class="toolbar">
          <el-button v-if="activeTab === 'long'" type="primary" :icon="Plus" @click="openLongCreate">
            新建长期目标
          </el-button>
          <el-button v-else type="primary" :icon="Plus" @click="openMidCreate">
            新建中期目标
          </el-button>
        </div>
      </div>

      <el-card shadow="never">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="长期目标" name="long">
            <el-table v-loading="goals.loading" :data="goals.longTermGoals" style="width: 100%">
              <el-table-column label="标题" min-width="220">
                <template #default="{ row }">
                  <strong>{{ row.title }}</strong>
                  <div v-if="row.description" class="muted">{{ row.description }}</div>
                </template>
              </el-table-column>
              <el-table-column label="状态" width="110">
                <template #default="{ row }">
                  <el-tag :type="statusType(row.status)">{{ row.status }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="140" align="right">
                <template #default="{ row }">
                  <el-button :icon="Edit" circle plain @click="openLongEdit(row)" />
                  <el-button :icon="Delete" circle plain type="danger" @click="deleteLong(row)" />
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>

          <el-tab-pane label="中期目标" name="mid">
            <el-table v-loading="goals.loading" :data="goals.midTermGoals" style="width: 100%">
              <el-table-column label="标题" min-width="220">
                <template #default="{ row }">
                  <strong>{{ row.title }}</strong>
                  <div v-if="row.description" class="muted">{{ row.description }}</div>
                </template>
              </el-table-column>
              <el-table-column label="长期目标" min-width="180">
                <template #default="{ row }">{{ longGoalTitle(row.longTermGoalId) }}</template>
              </el-table-column>
              <el-table-column label="日期" width="210">
                <template #default="{ row }">
                  {{ row.startDate || '-' }} 至 {{ row.targetDate || '-' }}
                </template>
              </el-table-column>
              <el-table-column label="状态" width="110">
                <template #default="{ row }">
                  <el-tag :type="statusType(row.status)">{{ row.status }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="140" align="right">
                <template #default="{ row }">
                  <el-button :icon="Edit" circle plain @click="openMidEdit(row)" />
                  <el-button :icon="Delete" circle plain type="danger" @click="deleteMid(row)" />
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
        </el-tabs>
      </el-card>

      <el-dialog v-model="longDialogVisible" :title="editingLongId ? '编辑长期目标' : '新建长期目标'" width="560px">
        <el-form label-position="top">
          <el-form-item label="标题">
            <el-input v-model="longForm.title" maxlength="160" />
          </el-form-item>
          <el-form-item label="状态">
            <el-segmented
              v-model="longForm.status"
              :options="[
                { label: '启用', value: 'ACTIVE' },
                { label: '归档', value: 'ARCHIVED' }
              ]"
            />
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="longForm.description" type="textarea" :rows="4" maxlength="2000" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="longDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveLong">保存</el-button>
        </template>
      </el-dialog>

      <el-dialog v-model="midDialogVisible" :title="editingMidId ? '编辑中期目标' : '新建中期目标'" width="620px">
        <el-form label-position="top">
          <el-form-item label="标题">
            <el-input v-model="midForm.title" maxlength="160" />
          </el-form-item>
          <el-form-item label="关联长期目标">
            <el-select v-model="midForm.longTermGoalId" clearable filterable style="width: 100%">
              <el-option
                v-for="goal in goals.activeLongTermGoals"
                :key="goal.id"
                :label="goal.title"
                :value="goal.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="状态">
            <el-segmented
              v-model="midForm.status"
              :options="[
                { label: '启用', value: 'ACTIVE' },
                { label: '归档', value: 'ARCHIVED' }
              ]"
            />
          </el-form-item>
          <el-form-item label="日期">
            <div class="toolbar" style="width: 100%">
              <el-date-picker v-model="midForm.startDate" type="date" value-format="YYYY-MM-DD" placeholder="开始日期" />
              <el-date-picker v-model="midForm.targetDate" type="date" value-format="YYYY-MM-DD" placeholder="目标日期" />
            </div>
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="midForm.description" type="textarea" :rows="4" maxlength="2000" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="midDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveMid">保存</el-button>
        </template>
      </el-dialog>
    </div>
  </AppLayout>
</template>
