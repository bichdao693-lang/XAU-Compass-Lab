<script setup>
import { inject, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const notify = inject('notify')

const username = ref('')
const password = ref('')
const formError = ref('')

async function handleLogin() {
  formError.value = ''
  if (!username.value.trim() || !password.value) {
    formError.value = '请输入用户名和密码'
    return
  }
  try {
    await auth.login(username.value.trim(), password.value)
    notify('登录成功，欢迎回来')
    router.push(route.query.redirect || '/')
  } catch (err) {
    formError.value = err.message || '登录失败'
  }
}
</script>

<template>
  <div class="card login-card">
    <h1 class="login-card__brand">XAU Compass Lab</h1>
    <p class="login-card__desc">登录后查看新闻分析、策略信号、历史回测与模拟交易数据。</p>

    <form class="login-form" @submit.prevent="handleLogin">
      <div class="field">
        <label class="field__label" for="login-username">用户名 <span class="req">*</span></label>
        <input id="login-username" v-model="username" class="input" :class="{ 'input--error': formError }" type="text" autocomplete="username" placeholder="请输入用户名" />
      </div>
      <div class="field">
        <label class="field__label" for="login-password">密码 <span class="req">*</span></label>
        <input id="login-password" v-model="password" class="input" :class="{ 'input--error': formError }" type="password" autocomplete="current-password" placeholder="请输入密码" />
      </div>
      <p v-if="formError" class="field__error" role="alert">{{ formError }}</p>
      <button class="button button--primary" type="submit" :disabled="auth.loading">{{ auth.loading ? '登录中...' : '登录' }}</button>
    </form>

    <div class="callout" style="margin-top:24px">
      首次使用需要先初始化管理员账号（见 README 启动指南）。普通账号由管理员在「创建账号」页面创建，这本身就是平台的权限控制机制。
    </div>
    <div class="button-row" style="margin-top:16px">
      <router-link class="button button--ghost button--sm" to="/register">管理员创建账号 →</router-link>
    </div>
  </div>
</template>
