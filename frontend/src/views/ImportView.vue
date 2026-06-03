<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { FolderOpened, Upload } from '@element-plus/icons-vue'
import AppLayout from '@/components/AppLayout.vue'
import { useImportStore } from '@/stores/importStore'

const imports = useImportStore()
const folderPath = ref('')
const selection = reactive({
  longTermGoals: [] as number[],
  midTermGoals: [] as number[],
  dailyTasks: [] as number[],
  habitCheckins: [] as number[]
})

const draft = computed(() => imports.currentJob?.draft)

async function importFolder() {
  if (!folderPath.value.trim()) {
    ElMessage.warning('请输入本地文件夹路径')
    return
  }
  try {
    await imports.importFolder(folderPath.value.trim())
    selectAll()
    ElMessage.success('已生成导入草稿')
  } catch (error) {
    ElMessage.error((error as Error).message)
  }
}

function selectAll() {
  if (!draft.value) return
  selection.longTermGoals = draft.value.longTermGoals.map((_, index) => index)
  selection.midTermGoals = draft.value.midTermGoals.map((_, index) => index)
  selection.dailyTasks = draft.value.dailyTasks.map((_, index) => index)
  selection.habitCheckins = draft.value.habitCheckins.map((_, index) => index)
}

async function applyDraft() {
  if (!imports.currentJob) return
  try {
    await imports.apply({ ...selection })
    ElMessage.success('已应用选中的导入草稿')
  } catch (error) {
    ElMessage.error((error as Error).message)
  }
}
</script>

<template>
  <AppLayout>
    <div class="page">
      <div class="page-header">
        <div>
          <h1 class="page-title">文件夹导入</h1>
          <p class="page-subtitle">读取本地 md/txt 文件，让 LLM 生成可确认的目标和任务草稿。</p>
        </div>
      </div>

      <el-card shadow="never" style="margin-bottom: 16px">
        <div class="toolbar">
          <el-input v-model="folderPath" placeholder="/Users/you/Documents/plans" clearable style="max-width: 620px" />
          <el-button type="primary" :icon="FolderOpened" :loading="imports.loading" @click="importFolder">
            扫描并整理
          </el-button>
        </div>
      </el-card>

      <el-alert
        v-if="imports.currentJob?.warnings.length"
        :title="imports.currentJob.warnings.join('；')"
        type="warning"
        show-icon
        :closable="false"
        style="margin-bottom: 16px"
      />

      <template v-if="draft">
        <div class="content-grid">
          <el-card shadow="never">
            <template #header>长期目标</template>
            <el-checkbox-group v-model="selection.longTermGoals">
              <div v-for="(item, index) in draft.longTermGoals" :key="`long-${index}`" class="draft-row">
                <el-checkbox :label="index">{{ item.title }}</el-checkbox>
                <div class="muted">{{ item.description }}</div>
              </div>
            </el-checkbox-group>
          </el-card>
          <el-card shadow="never">
            <template #header>中期目标</template>
            <el-checkbox-group v-model="selection.midTermGoals">
              <div v-for="(item, index) in draft.midTermGoals" :key="`mid-${index}`" class="draft-row">
                <el-checkbox :label="index">{{ item.title }}</el-checkbox>
                <div class="muted">{{ item.longTermGoalTitle || '未关联长期目标' }}</div>
              </div>
            </el-checkbox-group>
          </el-card>
        </div>

        <div class="content-grid" style="margin-top: 16px">
          <el-card shadow="never">
            <template #header>每日任务</template>
            <el-checkbox-group v-model="selection.dailyTasks">
              <div v-for="(item, index) in draft.dailyTasks" :key="`task-${index}`" class="draft-row">
                <el-checkbox :label="index">{{ item.title }}</el-checkbox>
                <div class="muted">{{ item.taskDate || '今天' }} · {{ item.priority }}</div>
              </div>
            </el-checkbox-group>
          </el-card>
          <el-card shadow="never">
            <template #header>固定打卡</template>
            <el-checkbox-group v-model="selection.habitCheckins">
              <div v-for="(item, index) in draft.habitCheckins" :key="`habit-${index}`" class="draft-row">
                <el-checkbox :label="index">{{ item.title }}</el-checkbox>
                <div class="muted">{{ item.date || '今天' }} · {{ item.completed ? '已完成' : '未完成' }}</div>
              </div>
            </el-checkbox-group>
          </el-card>
        </div>

        <div class="toolbar" style="justify-content: flex-end; margin-top: 16px">
          <el-button @click="selectAll">全选</el-button>
          <el-button type="primary" :icon="Upload" :loading="imports.applying" @click="applyDraft">
            应用选中草稿
          </el-button>
        </div>
      </template>

      <el-card v-else shadow="never">
        <el-empty description="输入本地文件夹路径后生成导入草稿" />
      </el-card>
    </div>
  </AppLayout>
</template>
