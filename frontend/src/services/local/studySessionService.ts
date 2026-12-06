/**
 * 背诵会话领域服务（纯前端版）。
 *
 * 与后端 study_service 的背诵部分语义对齐：
 * - 选词：到期复习优先（按 dueAt 升序）+ 新词（无状态或 status=new），
 *   按 sortOrder 稳定排序，取前 count 个。
 * - 会话持久化到 localStorage，支持恢复（同一时刻仅一个进行中的 recite 会话）。
 * - 提交答案：幂等（clientEventId）、推进复习算法、更新进度、判定完成。
 *
 * 本模块只做「背诵会话」的编排，底层状态推进复用 studyStorage.recordAnswer。
 */

import type { StudySession, StudySessionItem } from './studyData'
import { loadStudyData, mutateStudyData, nextId } from './studyStore'
import { vocabularyItems, getVocabularyItem } from './vocabularyData'
import { recordAnswer, getVocabState, allVocabStates } from './studyStorage'
import { dueBeforeTomorrow, todayStr } from './reviewAlgorithm'
import type { StaticVocabularyItem } from '@/types/staticVocabulary'

/** 背诵范围（与后端 ReciteScope 对齐）。 */
export interface ReciteScope {
  exam_type?: string
  topic?: string
  item_type?: string
}

/** 会话内条目 id 用计数器模拟（StudySessionItem.id 语义：会话内自增）。 */
function buildSessionItem(
  id: number,
  itemId: number,
  position: number,
): StudySessionItem {
  return {
    id,
    itemId,
    position,
    status: 'pending',
    payload: {},
    answeredAt: null,
  }
}

/** 选词：到期复习 + 新词，去重后取前 count 个。 */
function pickItems(scope: ReciteScope | undefined, count: number): StaticVocabularyItem[] {
  let pool = vocabularyItems()

  if (scope?.exam_type) {
    pool = pool.filter((i) => i.examTypes.includes(scope.exam_type as 'cet4' | 'cet6'))
  }
  if (scope?.topic) {
    pool = pool.filter((i) => i.topics.includes(scope.topic as never))
  }
  if (scope?.item_type) {
    pool = pool.filter((i) => i.itemType === scope.item_type)
  }

  const states = allVocabStates()
  const stateMap = new Map(states.map((s) => [s.itemId, s]))
  const today = todayStr()

  const dueReview = pool.filter((i) => {
    const s = stateMap.get(i.id)
    return (
      s !== undefined &&
      s.status !== 'new' &&
      dueBeforeTomorrow(s.dueAt, today)
    )
  })
  dueReview.sort((a, b) => {
    const da = stateMap.get(a.id)!.dueAt
    const db = stateMap.get(b.id)!.dueAt
    return da.localeCompare(db)
  })

  const newItems = pool.filter((i) => {
    const s = stateMap.get(i.id)
    return s === undefined || s.status === 'new'
  })
  // 池已按 sortOrder 稳定排序

  return [...dueReview, ...newItems].slice(0, count)
}

/** 取当前进行中的 recite 会话（若有）。 */
function activeReciteSession(): StudySession | null {
  const data = loadStudyData()
  const sessions = data.studySessions.filter(
    (s) => s.kind === 'recite' && s.status === 'in_progress',
  )
  sessions.sort((a, b) => b.id - a.id)
  return sessions[0] ?? null
}

/** 构建题面（RecitePrompt，snake_case 由 api 层映射）。 */
export interface RecitePromptLocal {
  session_item_id: number
  position: number
  item_id: number
  item_type: string
  display_text: string
  phonetic_br: string | null
  phonetic_us: string | null
  senses: Array<{ pos: string | null; meaning: string }>
  example: { en: string; zh: string } | null
  collocations: Array<{ text: string }>
  exam_types: string[]
  topics: string[]
}

function buildPrompt(item: StaticVocabularyItem, sessionItem: StudySessionItem): RecitePromptLocal {
  const example = item.examples[0]
    ? { en: item.examples[0].englishText, zh: item.examples[0].chineseText }
    : null
  const collocations = item.collocationItemIds
    .map((cid) => getVocabularyItem(cid))
    .filter((c): c is StaticVocabularyItem => Boolean(c))
    .map((c) => ({ text: c.displayText }))
  return {
    session_item_id: sessionItem.id,
    position: sessionItem.position,
    item_id: item.id,
    item_type: item.itemType,
    display_text: item.displayText,
    phonetic_br: item.phoneticBr,
    phonetic_us: item.phoneticUs,
    senses: item.senses.map((s) => ({
      pos: s.partOfSpeech,
      meaning: s.meaningCn,
    })),
    example,
    collocations,
    exam_types: item.examTypes,
    topics: item.topics,
  }
}

/** 取会话当前应显示的题面（第一个 pending 条目）。 */
function currentPrompt(session: StudySession): RecitePromptLocal | null {
  const items = [...session.items].sort((a, b) => a.position - b.position)
  for (const it of items) {
    if (it.status === 'pending') {
      const item = getVocabularyItem(it.itemId)
      if (!item) continue
      return buildPrompt(item, it)
    }
  }
  return null
}

function sessionProgress(session: StudySession): { answered: number; total: number; correct: number } {
  const total = session.items.length
  const answered = session.items.filter((i) => i.status === 'answered').length
  const correct = session.items.filter(
    (i) => i.status === 'answered' && (i.payload as { correct?: boolean }).correct === true,
  ).length
  return { answered, total, correct }
}

export interface StartSessionOut {
  session: {
    id: number
    kind: string
    status: string
    total: number
    answered: number
    correct: number
  }
  current: RecitePromptLocal | null
  today_new_learned: number
  today_new_target: number
  remaining: number
  resumed: boolean
}

/** 今日「至少答对一次」的去重词数（对齐后端 _count_new_learned_today）。 */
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

export function startReciteSession(
  scope: ReciteScope | undefined,
  count: number,
): StartSessionOut {
  const data = loadStudyData()
  const today = todayStr()
  const dailyTarget = data.settings.dailyNewLimit

  let session = activeReciteSession()
  const resumed = session !== null

  if (!session) {
    const picked = pickItems(scope, count)
    const id = nextId()
    const items = picked.map((item, idx) => buildSessionItem(nextId(), item.id, idx + 1))
    session = {
      id,
      kind: 'recite',
      scope: (scope ?? null) as Record<string, unknown> | null,
      studyDate: today,
      status: 'in_progress',
      items,
      finishedAt: null,
      createdAt: new Date().toISOString(),
    }
    data.studySessions.push(session)
    mutateStudyData(() => {})
  }

  const progress = sessionProgress(session)
  const current = currentPrompt(session)

  return {
    session: {
      id: session.id,
      kind: session.kind,
      status: session.status,
      total: progress.total,
      answered: progress.answered,
      correct: progress.correct,
    },
    current,
    today_new_learned: countNewLearnedToday(),
    today_new_target: dailyTarget,
    remaining: progress.total - progress.answered,
    resumed,
  }
}

export interface AnswerOut {
  rating: 'forgot' | 'fuzzy' | 'known'
  rating_label: string
  is_correct: boolean
  item_state: {
    status: string
    status_label: string
    step: number
    interval_days: number
    due_at: string | null
    due_date: string | null
    lapse_count: number
    consecutive_correct: number
  }
  progress: { answered: number; total: number; correct: number }
  finished: boolean
  next: RecitePromptLocal | null
  result: {
    total: number
    known: number
    fuzzy: number
    forgot: number
    study_date: string
  } | null
}

const RATING_LABELS: Record<string, string> = {
  forgot: '不认识',
  fuzzy: '模糊',
  known: '认识',
}

const STATUS_LABELS: Record<string, string> = {
  new: '新词',
  learning: '学习中',
  unfamiliar: '不熟悉',
  familiar: '基本掌握',
  mastered: '已掌握',
}

function itemStateOut(state: ReturnType<typeof getVocabState>): AnswerOut['item_state'] {
  const s = state!
  return {
    status: s.status,
    status_label: STATUS_LABELS[s.status] ?? s.status,
    step: s.step,
    interval_days: s.intervalDays,
    due_at: s.dueAt,
    due_date: s.dueAt.slice(0, 10),
    lapse_count: s.lapseCount,
    consecutive_correct: s.consecutiveCorrect,
  }
}

export class StudyStateError extends Error {}

export function submitReciteAnswer(
  sessionId: number,
  sessionItemId: number,
  clientEventId: string,
  rating: 'forgot' | 'fuzzy' | 'known',
  responseMs?: number,
): AnswerOut {
  const data = loadStudyData()
  const session = data.studySessions.find((s) => s.id === sessionId)
  if (!session) throw new StudyStateError('会话不存在')
  if (session.status !== 'in_progress') throw new StudyStateError('会话已结束')

  const sessionItem = session.items.find((i) => i.id === sessionItemId)
  if (!sessionItem) throw new StudyStateError('该题不属于当前会话')

  // 幂等：同一 clientEventId 已处理则返回当前状态
  const existingLog = data.reviewLogs.find((l) => l.clientEventId === clientEventId)
  if (existingLog) {
    const state = getVocabState(existingLog.itemId)
    const progress = sessionProgress(session)
    return {
      rating,
      rating_label: RATING_LABELS[rating],
      is_correct: existingLog.isCorrect === true,
      item_state: itemStateOut(state ?? {
        status: 'new', step: 0, intervalDays: 0, dueAt: '', lapseCount: 0, consecutiveCorrect: 0,
      } as never),
      progress,
      finished: false,
      next: currentPrompt(session),
      result: null,
    }
  }

  if (sessionItem.status === 'answered') {
    throw new StudyStateError('该题已作答')
  }

  // 推进复习算法（recordAnswer 内部幂等 + 写日志 + 更新状态）
  const result = recordAnswer({
    itemId: sessionItem.itemId,
    clientEventId,
    rating,
    gradingMode: 'self',
    isCorrect: rating === 'known',
    responseMs: responseMs ?? null,
    forgotCountsAsWrong: false, // 背诵：新词自评不认识不记错
  })

  // 标记会话条目已答
  sessionItem.status = 'answered'
  sessionItem.answeredAt = new Date().toISOString()
  sessionItem.payload = { correct: rating === 'known', rating }
  mutateStudyData(() => {})

  const progress = sessionProgress(session)
  const finished = progress.answered >= progress.total

  if (finished) {
    session.status = 'completed'
    session.finishedAt = new Date().toISOString()
    mutateStudyData(() => {})
  }

  return {
    rating,
    rating_label: RATING_LABELS[rating],
    is_correct: rating === 'known',
    item_state: itemStateOut(result.state),
    progress,
    finished,
    next: finished ? null : currentPrompt(session),
    result: finished ? buildResult(session) : null,
  }
}

function buildResult(session: StudySession): AnswerOut['result'] {
  const ratings: Record<string, number> = { known: 0, fuzzy: 0, forgot: 0 }
  for (const i of session.items) {
    const r = (i.payload as { rating?: string }).rating
    if (r && r in ratings) ratings[r] += 1
  }
  return {
    total: session.items.length,
    known: ratings.known,
    fuzzy: ratings.fuzzy,
    forgot: ratings.forgot,
    study_date: session.studyDate,
  }
}

export function abandonReciteSession(sessionId: number): void {
  const data = loadStudyData()
  const session = data.studySessions.find((s) => s.id === sessionId)
  if (session && session.status === 'in_progress') {
    session.status = 'abandoned'
    session.finishedAt = new Date().toISOString()
    mutateStudyData(() => {})
  }
}
