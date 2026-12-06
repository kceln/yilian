/**
 * 综合学习报告领域服务（纯前端版）。
 *
 * 完整移植后端 app/services/report_service.py 的聚合口径，数据源全部来自
 * localStorage 的学习记录。返回结构与 ReportOut（snake_case）一致，
 * 视图层无需改动。
 *
 * 统计口径（与后端严格一致）：
 * - 词汇作答：以 reviewLogs（只追加、幂等）为准，按 gradingMode 分流：
 *   self = 背诵自评，auto = 专项练习判分。
 * - 掌握状态：以 vocabStates.status 为准（复习算法增量维护）。
 * - 句子翻译：sentenceSessions[].items（status=submitted）。
 * - 真题练习：practiceSessions[].items（status=submitted）。
 * - 「今日 / 近 N 天」按 Asia/Shanghai 日历日计算。
 */

import { loadStudyData } from './studyStore'
import { allVocabStates } from './studyStorage'
import {
  getVocabularyItem,
  vocabularyItems,
  VOCABULARY_TOPIC_LABELS,
  VOCABULARY_TOPIC_ORDER,
} from './vocabularyData'
import { weaknessItemIds } from './studyStatsService'
import { dueBeforeTomorrow, todayStr } from './reviewAlgorithm'
import type { StudyGoals, VocabState, ReviewLog } from './studyData'

// 学习时长：系统未采集真实在线时长，故不展示、不虚构。
const HAS_DURATION_DATA = false

// 「长期未复习」判定：距上次复习超过该天数的已学习词
const STALE_DAYS = 15

// 薄弱主题判定：主题内薄弱词占比达到该比例即视为薄弱主题
const WEAK_TOPIC_RATIO = 0.25

// 近期错误统计窗口（天）
const RECENT_WRONG_DAYS = 30

const DEFAULT_GOALS: StudyGoals = {
  dailyNewWords: 20,
  dailyReviewWords: 30,
  dailyDrillQuestions: 0,
  dailySentences: 0,
}

type RangeKey = 'today' | '7d' | '30d' | 'all'

const RANGE_KEYS: RangeKey[] = ['today', '7d', '30d', 'all']

function normalizeRange(range: string): RangeKey {
  return (RANGE_KEYS as string[]).includes(range) ? (range as RangeKey) : 'all'
}

/** 把 ISO 时刻归一到上海日历日（YYYY-MM-DD）。 */
function localDay(iso: string): string {
  return iso.slice(0, 10)
}

/** 含今天在内的最近 n 个日历日字符串集合（升序）。 */
function recentDays(n: number, today: string): string[] {
  const days: string[] = []
  const [y, m, d] = today.split('-').map(Number)
  const base = new Date(Date.UTC(y, m - 1, d))
  for (let i = n - 1; i >= 0; i -= 1) {
    const dt = new Date(base.getTime() - i * 24 * 60 * 60 * 1000)
    days.push(dt.toISOString().slice(0, 10))
  }
  return days
}

// ============================================================
// 学习目标
// ============================================================

export function getGoals(): StudyGoals {
  const data = loadStudyData()
  return { ...data.goals }
}

export function updateGoals(payload: Partial<StudyGoals>): StudyGoals {
  const data = loadStudyData()
  if (typeof payload.dailyNewWords === 'number') {
    data.goals.dailyNewWords = payload.dailyNewWords
  }
  if (typeof payload.dailyReviewWords === 'number') {
    data.goals.dailyReviewWords = payload.dailyReviewWords
  }
  if (typeof payload.dailyDrillQuestions === 'number') {
    data.goals.dailyDrillQuestions = payload.dailyDrillQuestions
  }
  if (typeof payload.dailySentences === 'number') {
    data.goals.dailySentences = payload.dailySentences
  }
  // 目标为空结构时用默认值兜底（对应后端 get_or_create_goal）
  const g = data.goals
  const goals: StudyGoals = {
    dailyNewWords: g.dailyNewWords ?? DEFAULT_GOALS.dailyNewWords,
    dailyReviewWords: g.dailyReviewWords ?? DEFAULT_GOALS.dailyReviewWords,
    dailyDrillQuestions: g.dailyDrillQuestions ?? DEFAULT_GOALS.dailyDrillQuestions,
    dailySentences: g.dailySentences ?? DEFAULT_GOALS.dailySentences,
  }
  data.goals = goals
  return { ...goals }
}

// ============================================================
// 词汇掌握统计（累计口径，与范围无关）
// ============================================================

function masteryCounts(states: VocabState[]) {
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
  const today = todayStr()
  for (const s of states) {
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
    if (s.status !== 'new' && dueBeforeTomorrow(s.dueAt, today)) {
      counts.reviewDue += 1
    }
    if (s.wrongCount > 0) counts.wrong += 1
  }
  return counts
}

// ============================================================
// 主题分析
// ============================================================

function topicAnalysis(
  states: VocabState[],
  weakIds: Set<number>,
): Array<Record<string, unknown>> {
  const stateByItem = new Map(states.map((s) => [s.itemId, s]))
  const today = todayStr()

  const result: Array<Record<string, unknown>> = []
  for (const topic of VOCABULARY_TOPIC_ORDER) {
    // 该主题下的词条（静态词库全部已发布）
    const itemIds = allPublishedIdsForTopic(topic)
    let learned = 0
    let mastered = 0
    let familiar = 0
    let reviewDue = 0
    let weak = 0
    for (const iid of itemIds) {
      const s = stateByItem.get(iid)
      if (!s) continue
      learned += 1
      if (s.status === 'mastered') mastered += 1
      else if (s.status === 'familiar') familiar += 1
      if (s.status !== 'new' && dueBeforeTomorrow(s.dueAt, today)) reviewDue += 1
      if (weakIds.has(iid)) weak += 1
    }
    result.push({
      topic,
      label: VOCABULARY_TOPIC_LABELS[topic],
      total: itemIds.length,
      learned,
      mastered,
      familiar,
      review_due: reviewDue,
      weak,
      is_weak_topic: learned
        ? weak >= Math.max(1, Math.round(learned * WEAK_TOPIC_RATIO))
        : false,
    })
  }
  return result
}

/** 某主题下的全部词条 id（静态词库全量已发布，等价于后端 published + topic 过滤）。 */
function allPublishedIdsForTopic(topic: string): number[] {
  return vocabularyItems()
    .filter((i) => i.topics.includes(topic as never))
    .map((i) => i.id)
}

// ============================================================
// 近期错误较多 / 长期未复习
// ============================================================

function recentWrongItems(
  logs: ReviewLog[],
  limit = 10,
): Array<{ item_id: number; display_text: string; wrong_times: number }> {
  const cutoff = Date.now() - RECENT_WRONG_DAYS * 24 * 60 * 60 * 1000
  const counter = new Map<number, number>()
  for (const log of logs) {
    const t = new Date(log.createdAt).getTime()
    if (!log.createdAt || t < cutoff) continue
    const isWrong =
      (log.gradingMode === 'auto' && log.isCorrect === false) ||
      (log.gradingMode === 'self' && log.rating === 'forgot')
    if (isWrong) counter.set(log.itemId, (counter.get(log.itemId) ?? 0) + 1)
  }

  const entries = [...counter.entries()]
    .sort((a, b) => b[1] - a[1] || a[0] - b[0])
    .slice(0, limit)

  return entries.map(([itemId, wrongTimes]) => ({
    item_id: itemId,
    display_text: getVocabularyItem(itemId)?.displayText ?? '',
    wrong_times: wrongTimes,
  }))
}

function staleItems(
  states: VocabState[],
  limit = 10,
): Array<{ item_id: number; display_text: string; status: string; days_since: number }> {
  const cutoff = Date.now() - STALE_DAYS * 24 * 60 * 60 * 1000
  const result: Array<{ item_id: number; status: string; days_since: number }> = []

  for (const s of states) {
    if (s.status === 'new' || s.status === 'mastered') continue
    const last = s.lastReviewedAt || s.firstSeenAt
    if (!last) continue
    const t = new Date(last).getTime()
    if (t >= cutoff) continue
    result.push({
      item_id: s.itemId,
      status: s.status,
      days_since: Math.floor((Date.now() - t) / (24 * 60 * 60 * 1000)),
    })
  }
  result.sort((a, b) => b.days_since - a.days_since)
  const picked = result.slice(0, limit)

  return picked.map((i) => ({
    item_id: i.item_id,
    display_text: getVocabularyItem(i.item_id)?.displayText ?? '',
    status: i.status,
    days_since: i.days_since,
  }))
}

// ============================================================
// 趋势数据
// ============================================================

function dailyTrend(
  logs: ReviewLog[],
  sentenceSubmittedAt: string[],
  practiceSubmittedAt: string[],
  days: number,
) {
  const today = todayStr()
  const orderedDays = recentDays(days, today)
  const buckets: Record<string, Record<string, number>> = {}
  for (const d of orderedDays) {
    buckets[d] = { recite: 0, drill: 0, sentence: 0, practice: 0 }
  }

  for (const log of logs) {
    if (!log.createdAt) continue
    const d = localDay(log.createdAt)
    if (!buckets[d]) continue
    if (log.gradingMode === 'auto') buckets[d].drill += 1
    else if (log.gradingMode === 'self') buckets[d].recite += 1
  }
  for (const at of sentenceSubmittedAt) {
    const d = localDay(at)
    if (buckets[d]) buckets[d].sentence += 1
  }
  for (const at of practiceSubmittedAt) {
    const d = localDay(at)
    if (buckets[d]) buckets[d].practice += 1
  }

  return orderedDays.map((d) => ({ date: d, ...buckets[d] }))
}

function masteryTrend(states: VocabState[], days: number) {
  const today = todayStr()
  const orderedDays = recentDays(days, today)
  const byDay: Record<string, number> = {}
  for (const d of orderedDays) byDay[d] = 0

  for (const s of states) {
    if (s.status !== 'mastered') continue
    const anchor = s.masteredAt || s.firstSeenAt
    if (!anchor) continue
    const d = localDay(anchor)
    if (d in byDay) byDay[d] += 1
  }

  let running = 0
  return orderedDays.map((d) => {
    running += byDay[d]
    return { date: d, mastered: running }
  })
}

// ============================================================
// 今日任务（规则化建议）
// ============================================================

function todayTasks(
  states: VocabState[],
  logs: ReviewLog[],
  weakIds: Set<number>,
  goal: StudyGoals,
): Array<Record<string, unknown>> {
  const today = todayStr()
  const tasks: Array<Record<string, unknown>> = []

  // 1. 到期复习
  const dueIds = states.filter(
    (s) => s.status !== 'new' && s.status !== 'mastered' && dueBeforeTomorrow(s.dueAt, today),
  )
  if (dueIds.length) {
    tasks.push({
      kind: 'review_due',
      title: '到期词汇复习',
      count: dueIds.length,
      route: '/review',
      description: `有 ${dueIds.length} 个词已到复习时间`,
    })
  }

  // 2. 错词优先
  const wrongIds = states.filter((s) => s.wrongCount > 0)
  if (wrongIds.length) {
    tasks.push({
      kind: 'wrong_book',
      title: '错词强化',
      count: wrongIds.length,
      route: '/wrongbook',
      description: `有 ${wrongIds.length} 个错词待强化`,
    })
  }

  // 3. 薄弱词汇
  if (weakIds.size) {
    tasks.push({
      kind: 'weakness',
      title: '薄弱词汇专项',
      count: weakIds.size,
      route: '/weakness',
      description: `有 ${weakIds.size} 个薄弱词汇`,
    })
  }

  // 4. 长期未复习
  const stale = staleItems(states, 100)
  if (stale.length) {
    tasks.push({
      kind: 'stale_review',
      title: '长期未复习',
      count: stale.length,
      route: '/review',
      description: `有 ${stale.length} 个词超过 ${STALE_DAYS} 天未复习`,
    })
  }

  // 5. 每日目标对照（新词 / 练习）
  const todayLogs = logs.filter((l) => l.createdAt && localDay(l.createdAt) === today)
  const newLearned = new Set(
    todayLogs.filter((l) => l.gradingMode === 'self').map((l) => l.itemId),
  ).size
  if (goal.dailyNewWords > 0 && newLearned < goal.dailyNewWords) {
    tasks.push({
      kind: 'new_words',
      title: '新词背诵',
      count: goal.dailyNewWords - newLearned,
      route: '/recite',
      description: `今日已背 ${newLearned} / 目标 ${goal.dailyNewWords}`,
    })
  }
  if (goal.dailyDrillQuestions > 0) {
    const drillToday = todayLogs.filter((l) => l.gradingMode === 'auto').length
    if (drillToday < goal.dailyDrillQuestions) {
      tasks.push({
        kind: 'drill',
        title: '专项练习',
        count: goal.dailyDrillQuestions - drillToday,
        route: '/drill',
        description: `今日已练 ${drillToday} / 目标 ${goal.dailyDrillQuestions}`,
      })
    }
  }

  return tasks
}

// ============================================================
// 提交记录采集
// ============================================================

/** 句子已提交时刻列表（sentenceSessions[].items 里 submitted 的 submittedAt）。 */
function sentenceSubmittedAtList(): string[] {
  const data = loadStudyData()
  const out: string[] = []
  for (const s of data.sentenceSessions) {
    for (const i of s.items) {
      if (i.status === 'submitted' && i.submittedAt) out.push(i.submittedAt)
    }
  }
  return out
}

/** 真题已提交时刻列表。 */
function practiceSubmittedAtList(): string[] {
  const data = loadStudyData()
  const out: string[] = []
  for (const s of data.practiceSessions) {
    for (const i of s.items) {
      if (i.status === 'submitted' && i.submittedAt) out.push(i.submittedAt)
    }
  }
  return out
}

// ============================================================
// 综合报告聚合
// ============================================================

export function buildReport(range: string): Record<string, unknown> {
  const rangeKey = normalizeRange(range)
  const data = loadStudyData()
  const today = todayStr()

  const states = allVocabStates()
  const logs = data.reviewLogs
  const weakIds = new Set(weaknessItemIds())
  const goal = data.goals

  const sentenceAt = sentenceSubmittedAtList()
  const practiceAt = practiceSubmittedAtList()

  // 时间范围过滤
  const days = rangeKey === 'today' ? 1 : rangeKey === '7d' ? 7 : rangeKey === '30d' ? 30 : 0
  const daySet = days ? new Set(recentDays(days, today)) : null

  const inRange = (iso: string): boolean => {
    if (!daySet) return true
    return daySet.has(localDay(iso))
  }

  // 范围内词汇作答
  const rangeLogs = logs.filter((l) => l.createdAt && inRange(l.createdAt))
  const rangeRecite = rangeLogs.filter((l) => l.gradingMode === 'self').length
  const rangeDrill = rangeLogs.filter((l) => l.gradingMode === 'auto').length
  const rangeNewWords = new Set(
    rangeLogs.filter((l) => l.gradingMode === 'self').map((l) => l.itemId),
  ).size

  const rangeSentence = sentenceAt.filter(inRange).length
  const rangePractice = practiceAt.filter(inRange).length

  // 累计模块总量
  const mastery = masteryCounts(states)
  const drillAnswers = logs.filter((l) => l.gradingMode === 'auto').length
  const drillCorrect = logs.filter(
    (l) => l.gradingMode === 'auto' && l.isCorrect === true,
  ).length
  const drillAccuracy = drillAnswers ? Math.round((drillCorrect / drillAnswers) * 100) : null

  const sentenceTotal = sentenceAt.length
  const practiceTotal = practiceAt.length

  const drillSessionsDone = data.studySessions.filter(
    (s) => s.kind === 'drill' && s.status === 'completed',
  ).length
  const sentenceSessionsDone = data.sentenceSessions.filter(
    (s) => s.status === 'completed',
  ).length
  const practiceSessionsDone = data.practiceSessions.filter(
    (s) => s.status === 'completed',
  ).length
  const completedSessions = drillSessionsDone + sentenceSessionsDone + practiceSessionsDone

  // 主题分析
  const topics = topicAnalysis(states, weakIds)
  const weakTopics = topics.filter((t) => t.is_weak_topic === true)

  // 今日任务
  const tasks = todayTasks(states, logs, weakIds, goal)

  // 目标对照（今日实际）
  const todaySelfItemIds = new Set(
    logs
      .filter((l) => l.gradingMode === 'self' && l.createdAt && localDay(l.createdAt) === today)
      .map((l) => l.itemId),
  )
  const firstSeenToday = new Set(
    states.filter((s) => localDay(s.firstSeenAt) === today).map((s) => s.itemId),
  )
  const goalProgress = {
    new_words_done: [...todaySelfItemIds].filter((id) => firstSeenToday.has(id)).length,
    review_done: [...todaySelfItemIds].filter((id) => !firstSeenToday.has(id)).length,
    drill_done: logs.filter(
      (l) => l.gradingMode === 'auto' && l.createdAt && localDay(l.createdAt) === today,
    ).length,
    sentence_done: sentenceAt.filter((at) => localDay(at) === today).length,
    practice_done: practiceAt.filter((at) => localDay(at) === today).length,
  }

  // 趋势
  const trendDays = rangeKey === '30d' || rangeKey === 'all' ? 30 : rangeKey === '7d' ? 7 : 1
  const dailyTrendData = dailyTrend(logs, sentenceAt, practiceAt, trendDays)
  const masteryTrendData = masteryTrend(states, 30)

  return {
    range: rangeKey,
    today,
    timezone: 'Asia/Shanghai',
    has_duration_data: HAS_DURATION_DATA,
    daily_duration_minutes: null,
    counts: {
      learned_words: mastery.totalLearned,
      mastered_words: mastery.mastered,
      familiar_words: mastery.familiar,
      learning_words: mastery.learning,
      unfamiliar_words: mastery.unfamiliar,
      review_due: mastery.reviewDue,
      wrong_words: mastery.wrong,
      new_words_range: rangeNewWords,
      recite_range: rangeRecite,
      drill_range: rangeDrill,
      sentence_range: rangeSentence,
      practice_range: rangePractice,
      drill_answers_total: drillAnswers,
      drill_correct_total: drillCorrect,
      drill_accuracy: drillAccuracy,
      sentence_total: sentenceTotal,
      practice_total: practiceTotal,
      completed_sessions: completedSessions,
    },
    topics,
    weak_topics: weakTopics,
    recent_wrong_items: recentWrongItems(logs),
    stale_items: staleItems(states),
    daily_trend: dailyTrendData,
    mastery_trend: masteryTrendData,
    tasks,
    goals: {
      daily_new_words: goal.dailyNewWords,
      daily_review_words: goal.dailyReviewWords,
      daily_drill_questions: goal.dailyDrillQuestions,
      daily_sentences: goal.dailySentences,
    },
    goal_progress: goalProgress,
  }
}

export const reportServiceDefaults = { DEFAULT_GOALS, STALE_DAYS }
