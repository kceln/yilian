/**
 * localStorage 底层安全读写封装。
 *
 * 职责边界：只负责「安全地读写字符串」，不做业务判断、不做结构校验。
 * - JSON 解析失败 / localStorage 不可用 / 写入失败（隐私模式、空间不足）时，
 *   给出明确的可恢复错误，而不是静默吞掉或抛裸异常。
 * - 所有写操作返回结果对象，由上层决定如何提示用户。
 */

export class StorageError extends Error {
  readonly kind: 'unavailable' | 'quota' | 'parse' | 'unknown'

  constructor(kind: StorageError['kind'], message: string) {
    super(message)
    this.name = 'StorageError'
    this.kind = kind
  }
}

/** 写入结果：要么成功，要么携带可解释的错误。 */
export type WriteResult =
  | { ok: true }
  | { ok: false; error: StorageError }

function isStorageAvailable(): boolean {
  try {
    const probe = '__yilian_probe__'
    window.localStorage.setItem(probe, '1')
    window.localStorage.removeItem(probe)
    return true
  } catch {
    return false
  }
}

/** 读取一个 key 的原始字符串；不存在返回 null。 */
export function readRaw(key: string): string | null {
  if (!isStorageAvailable()) {
    throw new StorageError('unavailable', '浏览器本地存储不可用（可能是隐私模式或已被禁用）')
  }
  return window.localStorage.getItem(key)
}

/** 写入原始字符串，返回结果对象而非抛异常。 */
export function writeRaw(key: string, value: string): WriteResult {
  if (!isStorageAvailable()) {
    return {
      ok: false,
      error: new StorageError('unavailable', '浏览器本地存储不可用，无法保存学习记录'),
    }
  }
  try {
    window.localStorage.setItem(key, value)
    return { ok: true }
  } catch (error) {
    const isQuota =
      error instanceof DOMException &&
      (error.name === 'QuotaExceededError' ||
        error.name === 'NS_ERROR_DOM_QUOTA_REACHED')
    return {
      ok: false,
      error: new StorageError(
        isQuota ? 'quota' : 'unknown',
        isQuota
          ? '本地存储空间已满，无法保存。请清理浏览器数据或导出备份后重试。'
          : '保存学习记录失败，请重试或导出当前数据避免丢失。',
      ),
    }
  }
}

/** 读取 JSON；解析失败返回明确的 parse 错误（供上层做安全恢复）。 */
export function readJson<T>(key: string): T | null {
  const raw = readRaw(key)
  if (raw === null) return null
  try {
    return JSON.parse(raw) as T
  } catch {
    throw new StorageError(
      'parse',
      `学习数据已损坏，无法解析（${key}）。系统已停止覆盖，请导出当前内容以排查。`,
    )
  }
}

/** 写入 JSON（序列化后走 writeRaw）。 */
export function writeJson<T>(key: string, value: T): WriteResult {
  try {
    const raw = JSON.stringify(value)
    return writeRaw(key, raw)
  } catch {
    return {
      ok: false,
      error: new StorageError('unknown', '数据序列化失败，无法保存学习记录'),
    }
  }
}

/** 删除一个 key。 */
export function removeKey(key: string): void {
  if (!isStorageAvailable()) return
  window.localStorage.removeItem(key)
}
