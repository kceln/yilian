/**
 * 学习数据备份与恢复服务（第七阶段设置页的基础）。
 *
 * 提供：
 * - 导出整份学习数据为 JSON（下载）
 * - 从 JSON 导入（校验结构 / 预览摘要 / 导入前备份当前数据 / 去重 / 回滚）
 * - 清空（二次确认由 UI 层负责）
 */

import { createEmptyStudyData, type StudyData } from './studyData'
import { SCHEMA_VERSION } from './storageKeys'
import { clearStudyData, loadStudyData, replaceStudyData } from './studyStore'

/** 导出数据的外层信封（带版本与导出时间，便于导入校验）。 */
export interface BackupEnvelope {
  kind: 'yilian_cet_backup'
  exportedAt: string
  schemaVersion: number
  data: StudyData
}

/** 导入校验结果。 */
export type ImportValidation =
  | { ok: true; data: StudyData; summary: DataSummary }
  | { ok: false; error: string }

export interface DataSummary {
  vocabStates: number
  reviewLogs: number
  studySessions: number
  sentenceSubmissions: number
  practiceSubmissions: number
  masteredWords: number
}

function summarize(data: StudyData): DataSummary {
  return {
    vocabStates: data.vocabStates.length,
    reviewLogs: data.reviewLogs.length,
    studySessions: data.studySessions.length,
    sentenceSubmissions: data.sentenceSubmissions.length,
    practiceSubmissions: data.practiceSubmissions.length,
    masteredWords: data.vocabStates.filter((s) => s.status === 'mastered').length,
  }
}

/** 导出为信封对象（不触发下载，由 UI 层转字符串 + 下载）。 */
export function createBackup(): BackupEnvelope {
  return {
    kind: 'yilian_cet_backup',
    exportedAt: new Date().toISOString(),
    schemaVersion: SCHEMA_VERSION,
    data: loadStudyData(),
  }
}

/** 校验并解析一份导入内容（字符串）。 */
export function validateImport(text: string): ImportValidation {
  let parsed: unknown
  try {
    parsed = JSON.parse(text)
  } catch {
    return { ok: false, error: '文件不是有效的 JSON，无法导入。' }
  }

  if (typeof parsed !== 'object' || parsed === null) {
    return { ok: false, error: '备份文件结构不正确，无法导入。' }
  }

  // 兼容两种：直接是 StudyData，或带 kind 信封
  const envelope = parsed as Partial<BackupEnvelope>
  const rawData =
    envelope.kind === 'yilian_cet_backup' && envelope.data
      ? envelope.data
      : (parsed as Partial<StudyData>)

  const data = rawData as Partial<StudyData>
  if (
    typeof data !== 'object' ||
    data === null ||
    !Array.isArray(data.vocabStates) ||
    !Array.isArray(data.reviewLogs)
  ) {
    return { ok: false, error: '备份内容缺少必要的学习数据字段，无法导入。' }
  }

  const version = typeof data.schemaVersion === 'number' ? data.schemaVersion : 0
  if (version > SCHEMA_VERSION) {
    return {
      ok: false,
      error: `备份来自更新版本（v${version}），当前应用仅支持 v${SCHEMA_VERSION}。`,
    }
  }

  // 归一化为完整 StudyData
  const empty = createEmptyStudyData()
  const normalized: StudyData = {
    schemaVersion: SCHEMA_VERSION,
    seq: typeof data.seq === 'number' ? data.seq : empty.seq,
    vocabStates: data.vocabStates,
    reviewLogs: data.reviewLogs,
    studySessions: Array.isArray(data.studySessions) ? data.studySessions : [],
    sentenceSubmissions: Array.isArray(data.sentenceSubmissions)
      ? data.sentenceSubmissions
      : [],
    practiceSubmissions: Array.isArray(data.practiceSubmissions)
      ? data.practiceSubmissions
      : [],
    sentenceSessions: Array.isArray(data.sentenceSessions)
      ? data.sentenceSessions
      : [],
    practiceSessions: Array.isArray(data.practiceSessions)
      ? data.practiceSessions
      : [],
    practiceAttempts: Array.isArray(data.practiceAttempts)
      ? data.practiceAttempts
      : [],
    goals: { ...empty.goals, ...(data.goals ?? {}) },
    settings: { ...empty.settings, ...(data.settings ?? {}) },
  }

  return { ok: true, data: normalized, summary: summarize(normalized) }
}

/** 执行导入：先备份当前数据（返回备份字符串供回滚），再整体覆盖。 */
export function importData(data: StudyData): { ok: true; backupBefore: string } | { ok: false; error: string } {
  // 导入前备份当前数据
  const backupBefore = JSON.stringify(createBackup())
  const result = replaceStudyData(data)
  if (!result.ok) {
    return { ok: false, error: result.error.message }
  }
  return { ok: true, backupBefore }
}

/** 清空学习数据（二次确认由 UI 负责）。 */
export function clearAllData(): void {
  clearStudyData()
}
