<script setup>
import { computed, provide, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const toast = ref({ text: '', isError: false, visible: false })

const navItems = [
  { name: 'dashboard', label: '总览', path: '/' },
  { name: 'news', label: '新闻舆情', path: '/news' },
  { name: 'signals', label: '策略信号', path: '/signals' },
  { name: 'backtest', label: '历史回测', path: '/backtest' },
  { name: 'paper', label: '模拟交易', path: '/paper' },
  { name: 'risk', label: '风险事件', path: '/risk' },
  { name: 'notes', label: '研究备注', path: '/notes' }
]

const pageTitle = computed(() => route.meta.title || 'XAU Compass Lab')

function logout() {
  auth.logout()
  router.push({ name: 'login' })
}

function showToast(text, isError = false) {
  toast.value = { text, isError, visible: true }
  setTimeout(() => { toast.value.visible = false }, 3600)
}

provide('notify', showToast)
</script>

<template>
  <div v-if="route.meta.public" class="login-page">
    <router-view />
    <div v-if="toast.visible" class="toast" :class="{ 'toast--error': toast.isError }" role="status">{{ toast.text }}</div>
  </div>

  <div v-else class="app-shell">
    <div class="app-frame">
      <header class="app-header">
        <div class="app-header__top">
          <div>
            <p class="app-header__eyebrow">XAU Compass Lab · Gold Research</p>
            <h1 class="app-header__title">黄金研究实验室</h1>
            <p class="app-header__subtitle">把新闻、行情、信号、回测与模拟交易串成可检查、可复现的研究流程。仅用于研究与模拟，不涉及真实资金交易。</p>
          </div>
          <div v-if="auth.isAuthenticated" class="button-row">
            <span class="status-pill">{{ auth.user?.username }} · {{ auth.roles.join(' / ') }}</span>
            <button class="button button--ghost" type="button" @click="logout">退出登录</button>
          </div>
        </div>
        <nav class="app-nav" aria-label="主导航">
          <router-link v-for="item in navItems" :key="item.name" class="app-nav__link" :to="item.path">{{ item.label }}</router-link>
          <router-link v-if="auth.isAdmin" class="app-nav__link" to="/register">创建账号</router-link>
        </nav>
      </header>

      <main class="app-main">
        <div class="page">
          <div class="page__header">
            <div>
              <h2 class="page__title">{{ pageTitle }}</h2>
              <p class="page__desc">当前页面：{{ pageTitle }}</p>
            </div>
          </div>
          <router-view />
        </div>
      </main>
    </div>
    <div v-if="toast.visible" class="toast" :class="{ 'toast--error': toast.isError }" role="status">{{ toast.text }}</div>
  </div>
</template>
