/**
 * 匿名练习标识。
 *
 * 本阶段没有账号体系，用浏览器本地生成并持久化的随机串区分「谁在练习」。
 * 它不是身份认证：换浏览器、清缓存或换设备都会变成新用户，历史记录不会跟着走。
 * 页面上（题库首页、练习记录页）会把这条边界明确写给用户，避免误以为是账号。
 */
const STORAGE_KEY = 'yilian.clientId'
const PATTERN = /^[A-Za-z0-9_-]{8,64}$/

function randomSuffix(): string {
  const globalCrypto = globalThis.crypto
  if (globalCrypto && typeof globalCrypto.randomUUID === 'function') {
    return globalCrypto.randomUUID()
  }
  // 老浏览器兜底：时间戳 + 随机数，够用即可，不作为安全凭据
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`
}

let cached: string | null = null

export function getClientId(): string {
  if (cached) return cached

  try {
    const saved = window.localStorage.getItem(STORAGE_KEY)
    if (saved && PATTERN.test(saved)) {
      cached = saved
      return saved
    }
  } catch {
    // 隐私模式下 localStorage 可能不可用，退回内存内的临时标识
  }

  const generated = `web-${randomSuffix()}`
  try {
    window.localStorage.setItem(STORAGE_KEY, generated)
  } catch {
    // 存不下就只在本次会话内有效
  }
  cached = generated
  return generated
}
