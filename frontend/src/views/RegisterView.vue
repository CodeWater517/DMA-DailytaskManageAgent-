<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/authStore'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)

const form = reactive({
  displayName: '',
  email: '',
  password: ''
})

async function submit() {
  loading.value = true
  try {
    await auth.register(form)
    ElMessage.success('注册成功')
    router.push('/today')
  } catch (error) {
    ElMessage.error((error as Error).message)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="auth-page">
    <section class="auth-panel">
      <h1 class="auth-title">创建账号</h1>
      <p class="auth-subtitle">从长期目标开始，把今天变成一个可靠的推进点。</p>

      <el-form label-position="top" @submit.prevent="submit">
        <el-form-item label="昵称">
          <el-input v-model="form.displayName" maxlength="80" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" autocomplete="email" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password autocomplete="new-password" />
        </el-form-item>
        <el-button type="primary" native-type="submit" :loading="loading" style="width: 100%">
          注册并进入
        </el-button>
      </el-form>

      <p class="muted" style="margin-top: 18px">
        已有账号？
        <RouterLink to="/login">去登录</RouterLink>
      </p>
    </section>
  </main>
</template>
