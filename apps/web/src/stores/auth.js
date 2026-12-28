import { defineStore } from 'pinia'
import { api, clearTokens, getToken, setTokens } from '../lib/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: getToken(),
    user: JSON.parse(localStorage.getItem('xau_user') || 'null'),
    loading: false,
    error: ''
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
    roles: (state) => state.user?.roles || [],
    isAdmin: (state) => (state.user?.roles || []).includes('admin'),
    canTrade: (state) => (state.user?.roles || []).some((r) => r === 'admin' || r === 'trader')
  },
  actions: {
    async login(username, password) {
      this.loading = true
      this.error = ''
      try {
        const data = await api.login(username, password)
        setTokens(data.access_token, data.refresh_token)
        this.token = data.access_token
        this.user = data.user
        localStorage.setItem('xau_user', JSON.stringify(data.user))
        return data.user
      } catch (err) {
        this.error = err.message
        throw err
      } finally {
        this.loading = false
      }
    },
    logout() {
      clearTokens()
      localStorage.removeItem('xau_user')
      this.token = ''
      this.user = null
      this.error = ''
    }
  }
})
