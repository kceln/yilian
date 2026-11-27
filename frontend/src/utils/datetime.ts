/**
 * 时间展示工具。
 *
 * 后端在 SQLite 下把时间存成 UTC，序列化时不带时区后缀；
 * 直接 `new Date('2026-11-18T14:05:17')` 会被浏览器当成**本地时间**，
 * 导致显示比真实时间早 8 小时。这里统一补上 Z 再按本地时区渲染。
 */
export function parseServerTime(value: string | null | undefined): Date | null {
  if (!value) return null
  const hasZone = /([zZ]|[+-]\d{2}:?\d{2})$/.test(value)
  const date = new Date(hasZone ? value : `${value}Z`)
  return Number.isNaN(date.getTime()) ? null : date
}

function pad(value: number): string {
  return String(value).padStart(2, '0')
}

/** 2026-11-18 22:05 */
export function formatDateTime(value: string | null | undefined): string {
  const date = parseServerTime(value)
  if (!date) return '—'
  return (
    `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ` +
    `${pad(date.getHours())}:${pad(date.getMinutes())}`
  )
}

/** 22:05（只到分钟，用于同一天内的紧凑展示） */
export function formatTime(value: string | null | undefined): string {
  const date = parseServerTime(value)
  if (!date) return '—'
  return `${pad(date.getHours())}:${pad(date.getMinutes())}`
}
