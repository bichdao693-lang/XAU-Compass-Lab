import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import DashboardView from '../views/DashboardView.vue'
import NewsView from '../views/NewsView.vue'
import SignalsView from '../views/SignalsView.vue'
import BacktestView from '../views/BacktestView.vue'
import PaperView from '../views/PaperView.vue'
import RiskView from '../views/RiskView.vue'
import NotesView from '../views/NotesView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'

const routes = [
  { path: '/login', name: 'login', component: LoginView, meta: { public: true, title: '登录' } },
  { path: '/register', name: 'register', component: RegisterView, meta: { allowAnonymous: true, title: '创建账号' } },
  { path: '/', name: 'dashboard', component: DashboardView, meta: { title: '总览仪表盘' } },
  { path: '/news', name: 'news', component: NewsView, meta: { title: '新闻与舆情' } },
  { path: '/signals', name: 'signals', component: SignalsView, meta: { title: '策略信号' } },
  { path: '/backtest', name: 'backtest', component: BacktestView, meta: { title: '历史回测' } },
  { path: '/paper', name: 'paper', component: PaperView, meta: { title: '模拟交易' } },
  { path: '/risk', name: 'risk', component: RiskView, meta: { title: '风险事件' } },
  { path: '/notes', name: 'notes', component: NotesView, meta: { title: '研究备注' } },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !to.meta.allowAnonymous && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.name === 'login' && auth.isAuthenticated) {
    return { name: 'dashboard' }
  }
  return true
})

export default router
