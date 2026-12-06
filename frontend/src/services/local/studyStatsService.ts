/**
 * 学习统计领域服务（纯前端版）。
 *
 * 对齐后端 study_service 的 overview / wrong_book / bucket 列表，
 * 以及 weakness_service 的薄弱词汇识别算法。
 *
 * 分数模型（与 weakness_service 完全一致）：
 * - 专项练习答错 +3；背诵「不认识」+2；背诵「模糊」+1
 * - 近 7 天答错 +1
 * - 档位：step 0~1 +2；step 2~3 +1；step 4~5 +0
 * - 已到期 +1
 * - 阈值 4 分才算薄弱；未学习（new）与已掌握（mastered）不纳入。
 */

import { loadStudyData } from './studyStore'
import { allVocabStates } from './studyStorage'
import { vocabularyItems, getVocabularyItem, primaryMeaning } from './vocabularyData'
import { dueBeforeTomorrow, todayStr } from './reviewAlgorithm'
import type { VocabState } from './studyData'

// ============================================================
// overview
// ============================================================

export interface StudyOverviewCounts {
  word_count: number
  phrase_count: number
  new_due_today: number
  review_due_today: number
  mastered_count: number
  wrong_today: number
  weakness_count: number
  recommend_strengthen: number
}

export interface StudyOverview {
  counts: StudyOverviewCounts
  today: string
  timezone: string
  daily_new_target: number
}

/** 今日「至少答对一次」的去重词数。 */
function countNewLearnedToday(): number {
  const data = loadStudyData()
  const today = todayStr()
  const ids = new Set<number>()
  for (const log of data.reviewLogs) {
    if (log.rating === 'known' && log.createdAt.slice(0, 10) === today) {
      ids.add(log.itemId)
    }
  }
  return ids.size
}

export function buildOverview(): StudyOverview {
  const data = loadStudyData()
  const today = todayStr()
  const pool = vocabularyItems()
  const wordCount = pool.filter((i) => i.itemType === 'word').length
  const phraseCount = pool.filter((i) => i.itemType === 'phrase').length

  const states = allVocabStates()
  const masteredCount = states.filter((s) => s.status === 'mastered').length
  const reviewDue = states.filter(
    (s) => s.status !== 'new' && dueBeforeTomorrow(s.dueAt, today),
  ).length

  const dailyTarget = data.settings.dailyNewLimit
  const newLearned = countNewLearnedToday()
  const newDue = Math.max(0, dailyTarget - newLearned)

  const wrongStats = buildWrongBookStats()
  const weaknessIds = weaknessItemIds()

  return {
    counts: {
      word_count: wordCount,
      phrase_count: phraseCount,
      new_due_today: newDue,
      review_due_today: reviewDue,
      mastered_count: masteredCount,
      wrong_today: wrongStats.today_new,
      weakness_count: weaknessIds.length,
      recommend_strengthen: wrongStats.to_remaster + weaknessIds.length,
    },
    today,
    timezone: 'Asia/Shanghai',
    daily_new_target: dailyTarget,
  }
}

// ============================================================
// 错词本统计
// ============================================================

export interface WrongBookStats {
  total: number
  today_new: number
  to_remaster: number
  remastered: number
}

export function buildWrongBookStats(): WrongBookStats {
  const data = loadStudyData()
  const today = todayStr()
  let total = 0
  let todayNew = 0
  let toRemaster = 0
  let remastered = 0

  for (const s of data.vocabStates) {
    const isWrong = s.wrongCount > 0
    const hasLapsed = s.lapseCount > 0 || s.lastWrongAt !== null
    if (isWrong) {
      total += 1
      if (s.lastWrongAt && s.lastWrongAt.slice(0, 10) === today) todayNew += 1
      if (s.status !== 'mastered') toRemaster += 1
    } else if (hasLapsed) {
      remastered += 1
    }
  }
  return { total, today_new: todayNew, to_remaster: toRemaster, remastered }
}

// ============================================================
// 薄弱词汇
// ============================================================

const WEAKNESS_THRESHOLD = 4
const SCORE_DRILL_WRONG = 3
const SCORE_RECITE_FORGOT = 2
const SCORE_RECITE_FUZZY = 1
const SCORE_RECENT_LAPSE = 1
const SCORE_LOW_STEP = 2
const SCORE_MID_STEP = 1
const SCORE_DUE = 1

export interface WeaknessItem {
  item_id: number
  display_text: string
  meaning: string
  item_type: string
  status: string
  step: number
  score: number
  drill_wrong: number
  recite_forgot: number
  recite_fuzzy: number
  recent_lapse: number
  due_at: string | null
}

/** 聚合每条词的真实复习日志统计。 */
function aggregateLogs(): Map<number, { drillWrong: number; reciteForgot: number; reciteFuzzy: number; recentLapse: number }> {
  const data = loadStudyData()
  const cutoff = Date.now() - 7 * 24 * 60 * 60 * 1000
  const agg = new Map<number, { drillWrong: number; reciteForgot: number; reciteFuzzy: number; recentLapse: number }>()

  for (const log of data.reviewLogs) {
    let entry = agg.get(log.itemId)
    if (!entry) {
      entry = { drillWrong: 0, reciteForgot: 0, reciteFuzzy: 0, recentLapse: 0 }
      agg.set(log.itemId, entry)
    }
    if (log.gradingMode === 'auto' && log.isCorrect === false) {
      entry.drillWrong += 1
    } else if (log.gradingMode === 'self') {
      if (log.rating === 'forgot') entry.reciteForgot += 1
      else if (log.rating === 'fuzzy') entry.reciteFuzzy += 1
    }
    if (log.isCorrect === false || log.rating === 'forgot') {
      if (new Date(log.createdAt).getTime() >= cutoff) entry.recentLapse += 1
    }
  }
  return agg
}

/** 识别薄弱词汇，按分数降序。 */
export function weaknessItemIds(): number[] {
  const states = allVocabStates()
  if (states.length === 0) return []

  const publishedIds = new Set(vocabularyItems().map((i) => i.id))
  const logs = aggregateLogs()
  const today = todayStr()

  const result: { itemId: number; score: number }[] = []
  for (const s of states) {
    if (s.repetitions === 0 && !logs.has(s.itemId)) continue
    if (s.status === 'mastered') continue
    if (!publishedIds.has(s.itemId)) continue

    const agg = logs.get(s.itemId) ?? { drillWrong: 0, reciteForgot: 0, reciteFuzzy: 0, recentLapse: 0 }
    let score = 0
    score += agg.drillWrong * SCORE_DRILL_WRONG
    score += agg.reciteForgot * SCORE_RECITE_FORGOT
    score += agg.reciteFuzzy * SCORE_RECITE_FUZZY
    score += agg.recentLapse * SCORE_RECENT_LAPSE
    if (s.step <= 1) score += SCORE_LOW_STEP
    else if (s.step <= 3) score += SCORE_MID_STEP
    if (dueBeforeTomorrow(s.dueAt, today)) score += SCORE_DUE

    if (score < WEAKNESS_THRESHOLD) continue
    result.push({ itemId: s.itemId, score })
  }

  result.sort((a, b) => b.score - a.score || a.itemId - b.itemId)
  return result.map((r) => r.itemId)
}

/** 薄弱词汇列表（含展示字段）。 */
export function listWeakness(): WeaknessItem[] {
  const ids = weaknessItemIds()
  const logs = aggregateLogs()
  const states = allVocabStates()
  const stateMap = new Map(states.map((s) => [s.itemId, s]))

  const result: WeaknessItem[] = []
  for (const id of ids) {
    const item = getVocabularyItem(id)
    const s = stateMap.get(id)
    if (!item || !s) continue
    const agg = logs.get(id) ?? { drillWrong: 0, reciteForgot: 0, reciteFuzzy: 0, recentLapse: 0 }
    let score = 0
    score += agg.drillWrong * SCORE_DRILL_WRONG
    score += agg.reciteForgot * SCORE_RECITE_FORGOT
    score += agg.reciteFuzzy * SCORE_RECITE_FUZZY
    score += agg.recentLapse * SCORE_RECENT_LAPSE
    if (s.step <= 1) score += SCORE_LOW_STEP
    else if (s.step <= 3) score += SCORE_MID_STEP
    if (dueBeforeTomorrow(s.dueAt, todayStr())) score += SCORE_DUE

    result.push({
      item_id: id,
      display_text: item.displayText,
      meaning: primaryMeaning(item),
      item_type: item.itemType,
      status: s.status,
      step: s.step,
      score,
      drill_wrong: agg.drillWrong,
      recite_forgot: agg.reciteForgot,
      recite_fuzzy: agg.reciteFuzzy,
      recent_lapse: agg.recentLapse,
      due_at: s.dueAt,
    })
  }
  return result
}

// ============================================================
// 列表：错词本 / 待复习 / 已掌握 / 模糊
// ============================================================

function stateToBucket(s: VocabState) {
  const item = getVocabularyItem(s.itemId)
  if (!item) return null
  return {
    item_id: s.itemId,
    display_text: item.displayText,
    item_type: item.itemType,
    status: s.status,
    status_label: STATUS_LABELS[s.status] ?? s.status,
    step: s.step,
    due_at: s.dueAt,
    due_date: s.dueAt.slice(0, 10),
    wrong_count: s.wrongCount,
    last_reviewed_at: s.lastReviewedAt,
  }
}

const STATUS_LABELS: Record<string, string> = {
  new: '新词',
  learning: '学习中',
  unfamiliar: '不熟悉',
  familiar: '基本掌握',
  mastered: '已掌握',
}

export function listWrongBook() {
  const data = loadStudyData()
  const result = []
  const states = data.vocabStates
    .filter((s) => s.wrongCount > 0)
    .sort((a, b) => (b.lastWrongAt ?? '').localeCompare(a.lastWrongAt ?? ''))

  for (const s of states) {
    const item = getVocabularyItem(s.itemId)
    if (!item) continue
    result.push({
      item_id: s.itemId,
      display_text: item.displayText,
      item_type: item.itemType,
      status: s.status,
      status_label: STATUS_LABELS[s.status] ?? s.status,
      step: s.step,
      wrong_count: s.wrongCount,
      last_wrong_at: s.lastWrongAt,
      due_at: s.dueAt,
    })
  }
  return result
}

export function listBucket(
  statuses: string[] | null,
  dueOnly: boolean = false,
) {
  const data = loadStudyData()
  const today = todayStr()
  let states = data.vocabStates
  if (statuses) states = states.filter((s) => statuses.includes(s.status))
  if (dueOnly) {
    states = states.filter(
      (s) => s.status !== 'new' && dueBeforeTomorrow(s.dueAt, today),
    )
  }

  const result = []
  for (const s of states) {
    const bucket = stateToBucket(s)
    if (bucket) result.push(bucket)
  }
  return result
}
