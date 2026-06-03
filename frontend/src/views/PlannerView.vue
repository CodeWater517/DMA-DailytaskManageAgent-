<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Check, MagicStick } from '@element-plus/icons-vue'
import AppLayout from '@/components/AppLayout.vue'
import PlannerSuggestionPanel from '@/components/PlannerSuggestionPanel.vue'
import { plannerApi } from '@/api/plannerApi'
import type { PlannerSuggestion, PlannerSuggestionResponse } from '@/types/planner'
import { todayString } from '@/utils/date'

const router = useRouter()
const planDate = ref(todayString())
const loading = ref(false)
const adopting = ref(false)
const result = ref<PlannerSuggestionResponse | null>(null)
const selected = ref<number[]>([])

async function generate() {
  loading.value = true
  try {
    result.value = await plannerApi.suggestions(planDate.value)
    selected.value = result.value.suggestions.map((_, index) => index)
  } catch (error) {
    ElMessage.error((error as Error).message)
  } finally {
    loading.value = false
  }
}

function updateSuggestion(index: number, value: PlannerSuggestion) {
  if (!result.value) return
  result.value.suggestions.splice(index, 1, value)
}

async function adopt() {
  if (!result.value) return
  const suggestions = selected.value
    .map((index) => result.value?.suggestions[index])
    .filter((item): item is PlannerSuggestion => Boolean(item && item.title.trim()))

  if (suggestions.length === 0) {
    ElMessage.warning('请选择至少一条建议')
    return
  }

  adopting.value = true
  try {
    await plannerApi.adopt(planDate.value, suggestions)
    ElMessage.success('已采纳为每日任务')
    router.push({ name: 'today', query: { date: planDate.value } })
  } catch (error) {
    ElMessage.error((error as Error).message)
  } finally {
    adopting.value = false
  }
}
</script>

<template>
  <AppLayout>
    <div class="page">
      <div class="page-header">
        <div>
          <h1 class="page-title">规划建议</h1>
          <p class="page-subtitle">Planner Agent 会结合目标和最近完成情况生成简单建议。</p>
        </div>
        <div class="toolbar">
          <el-date-picker v-model="planDate" type="date" value-format="YYYY-MM-DD" :clearable="false" />
          <el-button type="primary" :icon="MagicStick" :loading="loading" @click="generate">
            生成建议
          </el-button>
        </div>
      </div>

      <el-card v-if="!result" shadow="never">
        <el-empty description="选择日期后生成今日规划建议" />
      </el-card>

      <template v-else>
        <el-alert :title="result.summary" type="success" show-icon :closable="false" style="margin-bottom: 16px" />
        <PlannerSuggestionPanel
          :suggestions="result.suggestions"
          :selected="selected"
          @update:selected="selected = $event"
          @change="updateSuggestion"
        />
        <div class="toolbar" style="justify-content: flex-end; margin-top: 16px">
          <el-button :icon="Check" type="primary" :loading="adopting" @click="adopt">
            采纳选中建议
          </el-button>
        </div>
      </template>
    </div>
  </AppLayout>
</template>
