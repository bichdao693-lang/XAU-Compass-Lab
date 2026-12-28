const API_BASE = import.meta.env.VITE_API_BASE_PATH || '/backend/api/v1'
const TOKEN_KEY = 'xau_access_token'
const REFRESH_KEY = 'xau_refresh_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setTokens(access, refresh) {
  if (access) localStorage.setItem(TOKEN_KEY, access)
  if (refresh) localStorage.setItem(REFRESH_KEY, refresh)
}

export function clearTokens() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(REFRESH_KEY)
}

function buildUrl(path, params) {
  const query = new URLSearchParams()
  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== '') {
        query.set(key, String(value))
      }
    }
  }
  const qs = query.toString()
  return `${API_BASE}${path}${qs ? `?${qs}` : ''}`
}

async function parseResponse(response) {
  try {
    return await response.json()
  } catch {
    throw new Error('服务返回了无法解析的内容，请检查后端是否已启动')
  }
}

export async function request(path, { method = 'GET', body, params, auth = true } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  const token = getToken()
  if (auth && token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(buildUrl(path, params), {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: 'no-store'
  })

  let payload = await parseResponse(response)
  if (response.status === 401 && auth && localStorage.getItem(REFRESH_KEY)) {
    try {
      const refreshed = await request('/auth/refresh', {
        method: 'POST',
        body: { refresh_token: localStorage.getItem(REFRESH_KEY) },
        auth: false
      })
      setTokens(refreshed.access_token)
      return request(path, { method, body, params, auth: true })
    } catch {
      clearTokens()
    }
  }

  if (!response.ok || !payload.success || payload.data === null || payload.data === undefined) {
    throw new Error(payload?.error?.message || `请求失败（${response.status}）`)
  }
  return payload.data
}

export const api = {
  health: () => request('/health', { auth: false }),
  login: (username, password) => request('/auth/login', { method: 'POST', body: { username, password }, auth: false }),
  register: (payload) => request('/auth/register', { method: 'POST', body: payload }),
  news: (params) => request('/news', { params }),
  newsDetail: (id) => request(`/news/${id}`),
  sentiment: (window = '4h') => request('/sentiment/aggregate', { params: { window } }),
  events: (params) => request('/events', { params }),
  signals: (params) => request('/signals', { params }),
  backtests: (params) => request('/backtest', { params }),
  backtestDetail: (id) => request(`/backtest/${id}`),
  createBacktest: (payload) => request('/backtest', { method: 'POST', body: payload }),
  paperOrders: (params) => request('/paper/orders', { params }),
  paperPositions: (params) => request('/paper/positions', { params }),
  paperAccount: () => request('/paper/account'),
  riskEvents: (params) => request('/risk/events', { params }),
  riskStatus: () => request('/risk/status'),
  notes: (params) => request('/notes', { params }),
  createNote: (payload) => request('/notes', { method: 'POST', body: payload }),
  updateNote: (id, payload) => request(`/notes/${id}`, { method: 'PATCH', body: payload }),
  deleteNote: (id) => request(`/notes/${id}`, { method: 'DELETE' })
}
