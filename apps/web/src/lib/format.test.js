import { describe, expect, it } from 'vitest'
import { formatNumber, formatPercent, formatDateTime, labelOf, STATUS_LABEL } from './format'

describe('format helpers', () => {
  it('formats numbers with fallback', () => {
    expect(formatNumber(1234.5, 2)).toBe('1,234.50')
    expect(formatNumber(null)).toBe('—')
  })

  it('formats percent with sign', () => {
    expect(formatPercent(0.1234, 2)).toBe('+12.34%')
    expect(formatPercent(-0.05, 1)).toBe('-5.0%')
    expect(formatPercent(undefined)).toBe('—')
  })

  it('handles invalid datetime', () => {
    expect(formatDateTime(null)).toBe('—')
    expect(formatDateTime('not-a-date')).toBe('not-a-date')
  })

  it('maps status labels', () => {
    expect(labelOf(STATUS_LABEL, 'completed')).toBe('已完成')
    expect(labelOf(STATUS_LABEL, 'unknown')).toBe('unknown')
  })
})
