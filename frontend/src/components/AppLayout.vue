<script setup lang="ts">
import {
  Aim,
  Calendar,
  Checked,
  DataLine,
  FolderOpened,
  MagicStick,
  Setting,
  SwitchButton
} from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

const router = useRouter()
const auth = useAuthStore()

function logout() {
  auth.logout()
  router.push({ name: 'login' })
}
</script>

<template>
  <el-container class="app-shell">
    <el-aside class="app-aside" width="220px">
      <div class="brand">daily-task-agent</div>
      <el-menu router :default-active="$route.path">
        <el-menu-item index="/today">
          <el-icon><Calendar /></el-icon>
          <span>今日计划</span>
        </el-menu-item>
        <el-menu-item index="/goals">
          <el-icon><Aim /></el-icon>
          <span>目标管理</span>
        </el-menu-item>
        <el-menu-item index="/habits">
          <el-icon><Checked /></el-icon>
          <span>每日打卡</span>
        </el-menu-item>
        <el-menu-item index="/planner">
          <el-icon><MagicStick /></el-icon>
          <span>规划建议</span>
        </el-menu-item>
        <el-menu-item index="/imports">
          <el-icon><FolderOpened /></el-icon>
          <span>文件导入</span>
        </el-menu-item>
        <el-menu-item index="/stats">
          <el-icon><DataLine /></el-icon>
          <span>统计概览</span>
        </el-menu-item>
        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <span>设置</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="app-header">
        <div class="muted">让目标每天往前走一点</div>
        <div class="toolbar">
          <span>{{ auth.user?.displayName || auth.user?.email }}</span>
          <el-button :icon="SwitchButton" plain @click="logout">退出</el-button>
        </div>
      </el-header>
      <el-main>
        <slot />
      </el-main>
    </el-container>
  </el-container>
</template>
