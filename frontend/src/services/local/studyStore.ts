/**
 * 学习数据仓库：读写整份 StudyData，做版本迁移与损坏恢复。
 *
 * 这是所有领域服务读写学习数据的唯一入口。领域服务（vocabulary/study/drill
 * /report 等）不直接碰 localStorage，而是通过这里的 load/save 拿整份数据，
 * 修改后再整体保存，从而保证「所有数据读写统一经过服务层」。
 */

import { createEmptyStudyData, type StudyData } from './studyData'
import { STORAGE_KEYS, SCHEMA_VERSION } from './storageKeys'
import { readJson, removeKey, writeJson, type WriteResult, StorageError } from './storageService'

/** 数据损坏或不可用时抛出的错误，携带原始原因供 UI 展示与恢复。 */
export class StudyDataError extends Error {
  readonly cause: StorageError | null
  readonly recoverable: boolean

  constructor(message: string, cause: StorageError | null, recoverable: boolean) {
    super(message)
    this.name = 'StudyDataError'
    this.cause = cause
    this.recoverable = recoverable
  }
}

/** 从「无版本」或「旧版本」迁移到当前版本。当前只有 v1，预留入口。 */
function migrate(data: unknown): StudyData {
  // schemaVersion 缺失视为旧数据（v0）——当前无 v0 历史，直接重建为空并保留提示。
  if (typeof data !== 'object' || data === null || !('schemaVersion' in data)) {
    throw new StudyDataError('学习数据结构无法识别，已阻止覆盖。请导出当前内容后处理。', null, true)
  }
  const d = data as Partial<StudyData>
  const version = typeof d.schemaVersion === 'number' ? d.schemaVersion : 0

  if (version > SCHEMA_VERSION) {
    throw new StudyDataError(
      `学习数据来自更新版本（v${version}），当前应用仅支持 v${SCHEMA_VERSION}，为避免损坏已停止加载。`,
      null,
      false,
    )
  }

  // v1 即为当前版本；未来版本号递增时在此补迁移分支。
  if (version < SCHEMA_VERSION) {
    // 预留：逐版本迁移
  }

  // 归一化：补全缺失字段，确保结构完整
  const empty = createEmptyStudyData()
  const result: StudyData = {
    schemaVersion: SCHEMA_VERSION,
    seq: typeof d.seq === 'number' ? d.seq : empty.seq,
    vocabStates: Array.isArray(d.vocabStates) ? d.vocabStates : [],
    reviewLogs: Array.isArray(d.reviewLogs) ? d.reviewLogs : [],
    studySessions: Array.isArray(d.studySessions) ? d.studySessions : [],
    sentenceSubmissions: Array.isArray(d.sentenceSubmissions) ? d.sentenceSubmissions : [],
    practiceSubmissions: Array.isArray(d.practiceSubmissions) ? d.practiceSubmissions : [],
    sentenceSessions: Array.isArray(d.sentenceSessions) ? d.sentenceSessions : [],
    practiceSessions: Array.isArray(d.practiceSessions) ? d.practiceSessions : [],
    practiceAttempts: Array.isArray(d.practiceAttempts) ? d.practiceAttempts : [],
    goals: { ...empty.goals, ...(typeof d.goals === 'object' && d.goals ? d.goals : {}) },
    settings: {
      ...empty.settings,
      ...(typeof d.settings === 'object' && d.settings ? d.settings : {}),
    },
  }
  return result
}

let cached: StudyData | null = null

/**
 * 读取整份学习数据。
 * - 首次读取做一次迁移与校验；损坏时抛 StudyDataError（可恢复提示）。
 * - 之后返回内存缓存（写操作会同步更新缓存），避免频繁 JSON.parse。
 */
export function loadStudyData(): StudyData {
  if (cached) return cached
  const raw = readJson<unknown>(STORAGE_KEYS.root)
  if (raw === null) {
    cached = createEmptyStudyData()
    return cached
  }
  cached = migrate(raw)
  return cached
}

/** 保存整份学习数据（同步写 localStorage）。返回结果对象供上层提示。 */
export function saveStudyData(): WriteResult {
  if (!cached) cached = loadStudyData()
  return writeJson(STORAGE_KEYS.root, cached)
}

/** 取数据后原地修改，再统一持久化。fn 内修改 cached，随后 save。 */
export function mutateStudyData(
  fn: (data: StudyData) => void,
): WriteResult {
  const data = loadStudyData()
  fn(data)
  return saveStudyData()
}

/** 分配一个自增 id（会话、句子、真题提交等）。 */
export function nextId(): number {
  const data = loadStudyData()
  data.seq += 1
  return data.seq
}

/** 生成幂等事件 id（client_event_id）。 */
export function newEventId(): string {
  const rand =
    typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
      ? crypto.randomUUID()
      : `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`
  return `evt-${rand}`
}

/** 重置内存缓存（供导入/清空后强制重新读取）。 */
export function invalidateCache(): void {
  cached = null
}

/** 清空学习数据（供设置页「清空」操作，二次确认后调用）。 */
export function clearStudyData(): void {
  removeKey(STORAGE_KEYS.root)
  invalidateCache()
}

/** 用一份完整数据整体覆盖（供导入功能）。返回写入结果。 */
export function replaceStudyData(data: StudyData): WriteResult {
  const migrated = migrate(data)
  cached = migrated
  return saveStudyData()
}
