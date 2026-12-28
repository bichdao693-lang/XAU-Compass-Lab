<script setup>
import { computed, inject, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../lib/api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const notify = inject('notify')

const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const roles = ref(['viewer'])
const isActive = ref(true)
const submitting = ref(false)
const formError = ref('')

const roleOptions = [
  { value: 'viewer', label: 'viewer · 只读查看' },
  { value: 'trader', label: 'trader · 可创建回测与备注' },
  { value: 'admin', label: 'admin · 管理员' }
]

const canRegister = computed(() => auth.isAdmin)

function toggleRole(role) {
  const idx = roles.value.indexOf(role)
  if (idx >= 0) roles.value.splice(idx, 1)
  else roles.value.push(role)
}

async function handleRegister() {
  formError.value = ''
  if (!username.value.trim() || !password.value) {
    formError.value = '请填写用户名和密码'
    return
  }
  if (password.value !== confirmPassword.value) {
    formError.value = '两次输入的密码不一致'
    return
  }
  if (roles.value.length === 0) {
    formError.value = '请至少选择一个角色'
    return
  }
  submitting.value = true
  try {
    await api.register({
      username: username.value.trim(),
      password: password.value,
      roles: roles.value,
      is_active: isActive.value
    })
    notify('账号创建成功')
    router.push('/')
  } catch (err) {
    formError.value = err.message || '创建失败'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="card login-card">
    <h1 class="login-card__brand">创建账号</h1>
    <p class="login-card__desc">该接口仅管理员可调用，用于创建 viewer / trader / admin 角色账号。</p>

    <div v-if="!canRegister" class="callout callout--warning" style="margin-bottom:24px">
      当前未以管理员身份登录。请先用管理员账号登录，再回到本页创建用户。
      <div class="button-row" style="margin-top:12px">
        <router-link class="button button--secondary button--sm" to="/login">前往登录</router-link>
      </div>
    </div>

    <form v-else class="login-form" @submit.prevent="handleRegister">
      <div class="field">
        <label class="field__label" for="reg-username">用户名 <span class="req">*</span></label>
        <input id="reg-username" v-model="username" class="input" type="text" autocomplete="username" placeholder="请输入用户名" />
      </div>
      <div class="field">
        <label class="field__label" for="reg-password">密码 <span class="req">*</span></label>
        <input id="reg-password" v-model="password" class="input" type="password" autocomplete="new-password" placeholder="请输入密码" />
      </div>
      <div class="field">
        <label class="field__label" for="reg-confirm">确认密码 <span class="req">*</span></label>
        <input id="reg-confirm" v-model="confirmPassword" class="input" type="password" autocomplete="new-password" placeholder="请再次输入密码" />
      </div>
      <div class="field">
        <span class="field__label">角色 <span class="req">*</span></span>
        <div class="chip-row">
          <button
            v-for="opt in roleOptions"
            :key="opt.value"
            type="button"
            class="chip"
            :class="{ 'chip--gold': roles.includes(opt.value), 'chip--neutral': !roles.includes(opt.value) }"
            :aria-pressed="roles.includes(opt.value)"
            @click="toggleRole(opt.value)"
          >{{ opt.label }}</button>
        </div>
      </div>
      <label style="display:flex;align-items:center;gap:8px;font-size:14px">
        <input v-model="isActive" type="checkbox" style="width:18px;height:18px;accent-color:var(--primary)" />
        账号启用
      </label>
      <p v-if="formError" class="field__error" role="alert">{{ formError }}</p>
      <button class="button button--primary" type="submit" :disabled="submitting">{{ submitting ? '创建中...' : '创建账号' }}</button>
    </form>
  </div>
</template>
