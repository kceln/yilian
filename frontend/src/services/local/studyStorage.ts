/**
 * 词汇学习状态的领域存储服务。
 *
 * 只做「学习记录的读写与状态维护」，复习算法的推进逻辑复用 reviewAlgorithm，
 * 与后端 study_service / drill_service 语义对齐。
 *
 * 关键不变量：
 * - 状态行（VocabState）是复习日志的计算结果，每次作答增量更新。
 * - 复习日志只追加，clientEventId 幂等去重。
 * - 同一天只推进一次档位（lastAdvancedOn）。
 */

import {
  applyRating,
  dueBeforeTomorrow,
  todayStr,
  ALGORITHM_VERSION,
} from './reviewAlgorithm'
import { loadStudyData, mutateStudyData } from './studyStore'
import type { GradingMode, MasteryStatus, Rating, VocabState } from './studyData'

/** 取某词条的状态行；不存在返回 null。 */
export function getVocabState(itemId: number): VocabState | null {
  const data = loadStudyData()
  return data.vocabStates.find((s) => s.itemId === itemId) ?? null
}

/** 取全部状态行。 */
export function allVocabStates(): VocabState[] {
  return loadStudyData().vocabStates
}

/** 取或建状态行（建时返回新对象，但先不入库，由调用方决定何时持久化）。 */
export function getOrCreateVocabState(itemId: number): VocabState {
  const data = loadStudyData()
  let state = data.vocabStates.find((s) => s.itemId === itemId)
  if (state) return state
  const now = new Date().toISOString()
  state = {
    itemId,
    status: 'new',
    step: 0,
    intervalDays: 0,
    dueAt: now,
    repetitions: 0,
    correctCount: 0,
    lapseCount: 0,
    consecutiveCorrect: 0,
    wrongCount: 0,
    lastRating: null,
    lastAdvancedOn: null,
    firstSeenAt: now,
    lastReviewedAt: null,
    lastWrongAt: null,
    masteredAt: null,
    masterySource: null,
    algorithmVersion: ALGORITHM_VERSION,
  }
  data.vocabStates.push(state)
  return state
}

/** 是否已到期复习（非 new 且 dueAt 早于明天）。 */
export function isDue(state: VocabState, today: string = todayStr()): boolean {
  return state.status !== 'new' && dueBeforeTomorrow(state.dueAt, today)
}

/** 记录一次作答并推进复习算法（幂等）。 */
export interface RecordAnswerInput {
  itemId: number
  clientEventId: string
  rating: Rating
  gradingMode: GradingMode
  isCorrect: boolean
  /** 自动判分的用户答案；自评可为 null */
  userAnswer?: string | null
  responseMs?: number | null
  /** 背诵新词自评「不认识」是否记入错词本（背诵不记，练习记） */
  forgotCountsAsWrong: boolean
}

export interface RecordAnswerResult {
  state: VocabState
  /** 该事件是否为首次处理（false 表示幂等重放，未重复计算） */
  applied: boolean
}

export function recordAnswer(input: RecordAnswerInput): RecordAnswerResult {
  const data = loadStudyData()
  const now = new Date()

  // 幂等：同 clientEventId 已处理则直接返回当前状态，不重复推进档位。
  const existing = data.reviewLogs.find((l) => l.clientEventId === input.clientEventId)
  if (existing) {
    const state = getVocabState(existing.itemId)
    if (state) return { state, applied: false }
    // 理论上日志存在则状态必存在；兜底返回新建状态但不写日志。
    return { state: getOrCreateVocabState(existing.itemId), applied: false }
  }

  const state = getOrCreateVocabState(input.itemId)
  const stepBefore = state.step
  const isNew = state.status === 'new'

  const outcome = applyRating({
    rating: input.rating,
    step: state.step,
    status: state.status,
    consecutiveCorrect: state.consecutiveCorrect,
    lastAdvancedOn: state.lastAdvancedOn,
    masteredAt: state.masteredAt,
    masterySource: state.masterySource,
    today: todayStr(now),
    now,
  })

  state.step = outcome.step
  state.status = outcome.status
  state.intervalDays = outcome.intervalDays
  state.dueAt = outcome.dueAt
  state.repetitions += outcome.repetitionsDelta
  state.correctCount += outcome.correctDelta
  state.lapseCount += outcome.lapseDelta
  state.consecutiveCorrect = outcome.consecutiveCorrect
  state.lastAdvancedOn = outcome.lastAdvancedOn
  state.lastReviewedAt = now.toISOString()
  state.algorithmVersion = ALGORITHM_VERSION
  state.lastRating = input.rating

  // 错词本：练习客观答错必记；背诵对「非新词」自评不认识才记。
  const shouldRecordWrong =
    input.rating === 'forgot' && (input.forgotCountsAsWrong || !isNew)
  if (shouldRecordWrong) {
    state.wrongCount += 1
    state.lastWrongAt = now.toISOString()
  }
  if (outcome.masteredAt) {
    state.masteredAt = outcome.masteredAt
    state.masterySource = 'algorithm'
  }
  if (outcome.status === 'mastered' && state.wrongCount > 0) {
    state.wrongCount = 0
  }

  // 写复习日志（只追加）
  data.reviewLogs.push({
    clientEventId: input.clientEventId,
    itemId: input.itemId,
    gradingMode: input.gradingMode,
    rating: input.rating,
    isCorrect: input.isCorrect,
    userAnswer: input.userAnswer ?? null,
    responseMs: input.responseMs ?? null,
    stepBefore,
    stepAfter: state.step,
    algorithmVersion: ALGORITHM_VERSION,
    createdAt: now.toISOString(),
  })

  return { state, applied: true }
}

/** 按状态筛选状态行（用于待复习/已掌握/模糊/错词本列表）。 */
export function statesByStatus(
  statuses: MasteryStatus[] | null,
  opts: { dueOnly?: boolean; wrongOnly?: boolean } = {},
): VocabState[] {
  const data = loadStudyData()
  const today = todayStr()
  let result = data.vocabStates
  if (statuses) result = result.filter((s) => statuses.includes(s.status))
  if (opts.dueOnly) result = result.filter((s) => isDue(s, today))
  if (opts.wrongOnly) result = result.filter((s) => s.wrongCount > 0)
  return result
}

/** 全部复习日志。 */
export function allReviewLogs() {
  return loadStudyData().reviewLogs
}

/** 掌握状态计数（累计口径，与后端 report_service 对齐）。 */
export function masteryCounts(): Record<string, number> {
  const data = loadStudyData()
  const today = todayStr()
  const counts = {
    new: 0,
    learning: 0,
    unfamiliar: 0,
    familiar: 0,
    mastered: 0,
    totalLearned: 0,
    reviewDue: 0,
    wrong: 0,
  }
  for (const s of data.vocabStates) {
    if (s.status === 'new') counts.new += 1
    else if (s.status === 'learning') {
      counts.learning += 1
      counts.totalLearned += 1
    } else if (s.status === 'unfamiliar') {
      counts.unfamiliar += 1
      counts.totalLearned += 1
    } else if (s.status === 'familiar') {
      counts.familiar += 1
      counts.totalLearned += 1
    } else if (s.status === 'mastered') {
      counts.mastered += 1
      counts.totalLearned += 1
    }
    if (isDue(s, today)) counts.reviewDue += 1
    if (s.wrongCount > 0) counts.wrong += 1
  }
  return counts
}

export { mutateStudyData }
