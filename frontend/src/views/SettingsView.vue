<script setup lang="ts">
import AppLayout from '@/components/AppLayout.vue'
import { useAuthStore } from '@/stores/authStore'

const auth = useAuthStore()
</script>

<template>
  <AppLayout>
    <div class="page">
      <div class="page-header">
        <div>
          <h1 class="page-title">设置</h1>
          <p class="page-subtitle">v1 只保留账户信息和本地运行说明。</p>
        </div>
      </div>

      <el-card shadow="never">
        <el-descriptions title="当前用户" :column="1" border>
          <el-descriptions-item label="昵称">{{ auth.user?.displayName }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ auth.user?.email }}</el-descriptions-item>
        </el-descriptions>
      </el-card>
    </div>
  </AppLayout>
</template>
