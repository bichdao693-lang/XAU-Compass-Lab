export function formatNumber(value, digits = 2) {
  if (value === null || value === undefined || value === '') return '—'
  const n = Number(value)
  if (Number.isNaN(n)) return String(value)
  return n.toLocaleString('zh-CN', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits
  })
}

export function formatPercent(value, digits = 2) {
  if (value === null || value === undefined || value === '') return '—'
  const n = Number(value)
  if (Number.isNaN(n)) return String(value)
  return `${n >= 0 ? '+' : ''}${(n * 100).toFixed(digits)}%`
}

export function formatDateTime(value) {
  if (!value) return '—'
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return String(value)
  return d.toLocaleString('zh-CN', { hour12: false })
}

export function formatDate(value) {
  if (!value) return '—'
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return String(value)
  return d.toLocaleDateString('zh-CN')
}

export const DIRECTION_LABEL = {
  BUY: '做多',
  SELL: '做空',
  HOLD: '观望'
}

export const STATUS_LABEL = {
  pending: '等待中',
  running: '进行中',
  completed: '已完成',
  failed: '失败',
  open: '持仓中',
  closed: '已平仓',
  filled: '已成交',
  rejected: '已拒绝'
}

export function labelOf(map, value) {
  return map[value] || value || '—'
}
