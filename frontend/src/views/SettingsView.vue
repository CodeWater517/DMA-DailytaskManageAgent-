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
          <p class="page-subtitle">查看账户信息和本地模型 API 配置说明。</p>
        </div>
      </div>

      <el-card shadow="never" style="margin-bottom: 16px">
        <el-descriptions title="当前用户" :column="1" border>
          <el-descriptions-item label="昵称">{{ auth.user?.displayName }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ auth.user?.email }}</el-descriptions-item>
        </el-descriptions>
      </el-card>

      <el-card shadow="never">
        <template #header>外部大模型 API</template>
        <el-descriptions :column="1" border>
          <el-descriptions-item label="配置文件">backend/.env</el-descriptions-item>
          <el-descriptions-item label="API Key">OPENAI_API_KEY</el-descriptions-item>
          <el-descriptions-item label="模型">OPENAI_MODEL</el-descriptions-item>
          <el-descriptions-item label="兼容服务地址">OPENAI_BASE_URL（可选）</el-descriptions-item>
        </el-descriptions>
        <el-alert
          title="修改 backend/.env 后需要重启 Django 后端。不要把真实 API key 提交到 Git。"
          type="info"
          show-icon
          :closable="false"
          style="margin-top: 14px"
        />
      </el-card>
    </div>
  </AppLayout>
</template>
