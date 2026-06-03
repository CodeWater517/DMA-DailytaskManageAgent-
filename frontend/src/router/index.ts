import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import TodayView from '@/views/TodayView.vue'
import GoalsView from '@/views/GoalsView.vue'
import HabitsView from '@/views/HabitsView.vue'
import ImportView from '@/views/ImportView.vue'
import PlannerView from '@/views/PlannerView.vue'
import SettingsView from '@/views/SettingsView.vue'
import StatsView from '@/views/StatsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/today' },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
    { path: '/today', name: 'today', component: TodayView, meta: { requiresAuth: true } },
    { path: '/goals', name: 'goals', component: GoalsView, meta: { requiresAuth: true } },
    { path: '/habits', name: 'habits', component: HabitsView, meta: { requiresAuth: true } },
    { path: '/planner', name: 'planner', component: PlannerView, meta: { requiresAuth: true } },
    { path: '/imports', name: 'imports', component: ImportView, meta: { requiresAuth: true } },
    { path: '/stats', name: 'stats', component: StatsView, meta: { requiresAuth: true } },
    { path: '/settings', name: 'settings', component: SettingsView, meta: { requiresAuth: true } }
  ]
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if ((to.name === 'login' || to.name === 'register') && auth.isAuthenticated) {
    return { name: 'today' }
  }
  if (auth.isAuthenticated && !auth.user) {
    try {
      await auth.loadMe()
    } catch {
      auth.logout()
      return { name: 'login' }
    }
  }
  return true
})

export default router
