/**
 * 词汇专项练习领域服务（纯前端版）。
 *
 * 与后端 app/services/drill_service.py 语义对齐：
 * - 出题：选择题四选一，干扰项从真实词库采样（释义不与正确项重复、彼此不重复）。
 * - 五种题型：英译中 / 中译英 / 词义辨析 / 词组搭配 / 混合。
 * - 自动判分：答对映射 Rating.KNOWN，答错映射 Rating.FORGOT，复用同一套
 *   间隔复习算法与错词本（复用 studyStorage.recordAnswer）。
 * - 幂等：clientEventId 去重，重放返回第一次结果。
 * - 会话持久化到 localStorage，支持恢复。
 *
 * 本模块只做「专项练习」的编排，底层状态推进复用 studyStorage.recordAnswer，
 * 会话存储复用 studyData.StudySession（kind='drill'，payload 存题面快照）。
 */

import type { StudySession, StudySessionItem } from './studyData'
import { loadStudyData, mutateStudyData, nextId } from './studyStore'
import { vocabularyItems, getVocabularyItem } from './vocabularyData'
import { recordAnswer, allVocabStates } from './studyStorage'
import { dueBeforeTomorrow, todayStr } from './reviewAlgorithm'
import type { StaticVocabularyItem, VocabularyTopic } from '@/types/staticVocabulary'

// ============================================================
// 常量
// ============================================================

const DEFAULT_COUNT = 20
const MIN_COUNT = 5
const MAX_COUNT = 50
const DISTRACTOR_COUNT = 3

type DrillMode = 'en_to_zh' | 'zh_to_en' | 'meaning_choice' | 'collocation' | 'mixed'
type ConcreteMode = 'en_to_zh' | 'zh_to_en' | 'meaning_choice' | 'collocation'

const CONCRETE_TYPES: ConcreteMode[] = [
  'en_to_zh',
  'zh_to_en',
  'meaning_choice',
  'collocation',
]

export class DrillStateError extends Error {}

/** 从 session item 的 payload 安全还原题面快照。 */
function asSnapshot(payload: Record<string, unknown>): DrillQuestionSnapshot {
  return payload as unknown as DrillQuestionSnapshot
}

// ============================================================
// 题面快照类型（存进 session item payload）
// ============================================================

interface DrillOption {
  text: string
  correct: boolean
}

interface DrillQuestionSnapshot {
  type: string
  prompt: string
  prompt_phonetic: string | null
  prompt_hint: string
  options: DrillOption[]
  answer: string
  explanation: string
  /** 答题后回填 */
  user_answer?: string
  correct?: boolean
}

// ============================================================
// 词库辅助（对齐后端 _item_sense / _item_display / _item_phonetic）
// ============================================================

function itemSense(item: StaticVocabularyItem): { pos: string | null; meaning: string } | null {
  const s = item.senses[0]
  if (!s) return null
  if (item.itemType === 'word') {
    return { pos: s.partOfSpeech, meaning: s.meaningCn }
  }
  return { pos: null, meaning: s.meaningCn }
}

function itemDisplay(item: StaticVocabularyItem): string {
  return item.displayText
}

function itemPhonetic(item: StaticVocabularyItem): string | null {
  return item.itemType === 'word' ? item.phoneticBr : null
}

function senseMeaning(item: StaticVocabularyItem): string {
  const sense = itemSense(item)
  return sense ? sense.meaning : ''
}

// ============================================================
// 干扰项采样（对齐后端 _sample_distractors）
// ============================================================

function sampleDistractors(
  correctItem: StaticVocabularyItem,
  candidates: StaticVocabularyItem[],
  meaningGetter: (item: StaticVocabularyItem) => string,
  rng: () => number,
): Array<{ item_id: number; text: string; meaning: string }> {
  const correctMeaning = meaningGetter(correctItem)
  const eligible = candidates.filter(
    (c) => c.id !== correctItem.id && meaningGetter(c) !== correctMeaning,
  )
  // 按释义去重
  const seenMeaning = new Set<string>()
  const unique: StaticVocabularyItem[] = []
  for (const c of eligible) {
    const m = meaningGetter(c)
    if (seenMeaning.has(m)) continue
    seenMeaning.add(m)
    unique.push(c)
  }
  if (unique.length < DISTRACTOR_COUNT) return []
  const picked = sample(unique, DISTRACTOR_COUNT, rng)
  return picked.map((c) => ({
    item_id: c.id,
    text: itemDisplay(c),
    meaning: meaningGetter(c),
  }))
}

/** Fisher-Yates 抽样（返回新数组，不修改原数组）。 */
function sample<T>(arr: T[], n: number, rng: () => number): T[] {
  const copy = [...arr]
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1))
    ;[copy[i], copy[j]] = [copy[j], copy[i]]
  }
  return copy.slice(0, n)
}

/** 洗牌（返回新数组）。 */
function shuffle<T>(arr: T[], rng: () => number): T[] {
  const copy = [...arr]
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1))
    ;[copy[i], copy[j]] = [copy[j], copy[i]]
  }
  return copy
}

// ============================================================
// 题目生成（对齐后端 _build_*）
// ============================================================

function buildEnToZh(
  item: StaticVocabularyItem,
  pool: StaticVocabularyItem[],
  rng: () => number,
): DrillQuestionSnapshot | null {
  const sense = itemSense(item)
  if (!sense) return null
  const candidates = pool.filter((i) => i.itemType === item.itemType)
  const distractors = sampleDistractors(item, candidates, senseMeaning, rng)
  if (!distractors.length) return null
  const options: DrillOption[] = [
    { text: sense.meaning, correct: true },
    ...distractors.map((d) => ({ text: d.meaning, correct: false })),
  ]
  const shuffled = shuffle(options, rng)
  return {
    type: 'en_to_zh',
    prompt: itemDisplay(item),
    prompt_phonetic: itemPhonetic(item),
    prompt_hint: '选出正确的中文释义',
    options: shuffled,
    answer: sense.meaning,
    explanation: sense.meaning,
  }
}

function buildZhToEn(
  item: StaticVocabularyItem,
  pool: StaticVocabularyItem[],
  rng: () => number,
): DrillQuestionSnapshot | null {
  const sense = itemSense(item)
  if (!sense) return null
  const candidates = pool.filter((i) => i.itemType === item.itemType)
  const distractors = sampleDistractors(item, candidates, senseMeaning, rng)
  if (!distractors.length) return null
  const options: DrillOption[] = [
    { text: itemDisplay(item), correct: true },
    ...distractors.map((d) => ({ text: d.text, correct: false })),
  ]
  const shuffled = shuffle(options, rng)
  return {
    type: 'zh_to_en',
    prompt: sense.meaning,
    prompt_phonetic: null,
    prompt_hint: '选出对应的英文',
    options: shuffled,
    answer: itemDisplay(item),
    explanation: sense.meaning,
  }
}

function buildMeaningChoice(
  item: StaticVocabularyItem,
  pool: StaticVocabularyItem[],
  topicMap: Map<number, Set<string>>,
  rng: () => number,
): DrillQuestionSnapshot | null {
  if (item.itemType !== 'word') return null
  const sense = itemSense(item)
  if (!sense) return null
  const candidates = pool.filter((i) => i.itemType === 'word' && i.id !== item.id)
  const myTopics = topicMap.get(item.id) ?? new Set<string>()
  const sameTopic = candidates.filter((i) => {
    const t = topicMap.get(i.id) ?? new Set<string>()
    return [...t].some((x) => myTopics.has(x))
  })
  const chosenPool = sameTopic.length >= DISTRACTOR_COUNT ? sameTopic : candidates
  const distractors = sampleDistractors(item, chosenPool, senseMeaning, rng)
  if (!distractors.length) return null
  const options: DrillOption[] = [
    { text: sense.meaning, correct: true },
    ...distractors.map((d) => ({ text: d.meaning, correct: false })),
  ]
  const shuffled = shuffle(options, rng)
  return {
    type: 'meaning_choice',
    prompt: itemDisplay(item),
    prompt_phonetic: itemPhonetic(item),
    prompt_hint: '选出最准确的中文释义',
    options: shuffled,
    answer: sense.meaning,
    explanation: sense.meaning,
  }
}

function buildCollocation(
  item: StaticVocabularyItem,
  pool: StaticVocabularyItem[],
  rng: () => number,
): DrillQuestionSnapshot | null {
  if (item.itemType !== 'phrase') return null
  const sense = itemSense(item)
  if (!sense) return null
  const candidates = pool.filter((i) => i.itemType === 'phrase')
  const distractors = sampleDistractors(item, candidates, senseMeaning, rng)
  if (!distractors.length) return null
  const options: DrillOption[] = [
    { text: itemDisplay(item), correct: true },
    ...distractors.map((d) => ({ text: d.text, correct: false })),
  ]
  const shuffled = shuffle(options, rng)
  return {
    type: 'collocation',
    prompt: sense.meaning,
    prompt_phonetic: null,
    prompt_hint: '选出正确的英文搭配',
    options: shuffled,
    answer: itemDisplay(item),
    explanation: sense.meaning,
  }
}

function buildQuestion(
  item: StaticVocabularyItem,
  pool: StaticVocabularyItem[],
  topicMap: Map<number, Set<string>>,
  qtype: ConcreteMode,
  rng: () => number,
): DrillQuestionSnapshot | null {
  switch (qtype) {
    case 'en_to_zh':
      return buildEnToZh(item, pool, rng)
    case 'zh_to_en':
      return buildZhToEn(item, pool, rng)
    case 'meaning_choice':
      return buildMeaningChoice(item, pool, topicMap, rng)
    case 'collocation':
      return buildCollocation(item, pool, rng)
  }
}

// ============================================================
// 范围过滤（对齐后端 _apply_scope / _apply_special_scope）
// ============================================================

interface DrillScope {
  exam_type?: string
  topic?: string
  item_type?: string
}

interface StartDrillInput {
  mode: DrillMode
  scope?: DrillScope
  special?: 'wrong' | 'due' | null
  only_type?: string | null
  count?: number
  seed?: number
  item_ids?: number[]
}

function applyScope(pool: StaticVocabularyItem[], scope?: DrillScope): StaticVocabularyItem[] {
  if (!scope) return pool
  let result = pool
  if (scope.exam_type) {
    const et = scope.exam_type
    result = result.filter((i) => i.examTypes.includes(et as 'cet4' | 'cet6'))
  }
  if (scope.topic) {
    const t = scope.topic
    result = result.filter((i) => i.topics.includes(t as VocabularyTopic))
  }
  if (scope.item_type) {
    const it = scope.item_type
    result = result.filter((i) => i.itemType === it)
  }
  return result
}

function applySpecialScope(
  pool: StaticVocabularyItem[],
  special: 'wrong' | 'due' | null,
): StaticVocabularyItem[] {
  if (special === 'wrong') {
    const wrongIds = new Set(
      allVocabStates().filter((s) => s.wrongCount > 0).map((s) => s.itemId),
    )
    return pool.filter((i) => wrongIds.has(i.id))
  }
  if (special === 'due') {
    const today = todayStr()
    const dueIds = new Set(
      allVocabStates()
        .filter((s) => s.status !== 'new' && dueBeforeTomorrow(s.dueAt, today))
        .map((s) => s.itemId),
    )
    return pool.filter((i) => dueIds.has(i.id))
  }
  return pool
}

// ============================================================
// 会话内辅助
// ============================================================

function sessionProgress(session: StudySession): {
  answered: number
  total: number
  correct: number
} {
  const total = session.items.length
  const answered = session.items.filter((i) => i.status === 'answered').length
  const correct = session.items.filter(
    (i) => i.status === 'answered' && asSnapshot(i.payload).correct === true,
  ).length
  return { answered, total, correct }
}

function buildSessionItem(id: number, itemId: number, position: number): StudySessionItem {
  return { id, itemId, position, status: 'pending', payload: {}, answeredAt: null }
}

// ============================================================
// 对外输出类型（snake_case，与后端 drill.py schema 对齐）
// ============================================================

export interface DrillQuestionOut {
  session_item_id: number
  position: number
  item_id: number
  type: string
  prompt: string
  prompt_phonetic: string | null
  prompt_hint: string
  options: DrillOption[]
  status?: string
}

export interface DrillStartOut {
  session_id: number
  total: number
  questions: DrillQuestionOut[]
  skipped: number[]
}

export interface DrillSessionOut {
  session_id: number
  status: string
  total: number
  questions: DrillQuestionOut[]
}

export interface DrillAnswerOut {
  is_correct: boolean
  correct_answer: string
  explanation: string | null
  progress: { answered: number; total: number; correct: number }
  finished: boolean
  result: DrillResultOut | null
}

export interface DrillResultOut {
  total: number
  correct: number
  wrong: number
  accuracy: number
  topics: string[]
  wrong_items: Array<{
    item_id: number
    text: string
    user_answer: string | null
    correct_answer: string | null
  }>
  recommend_review: Array<{ item_id: number; text: string }>
  study_date: string
}

// ============================================================
// 组卷
// ============================================================

export function startDrill(input: StartDrillInput): DrillStartOut {
  if (input.mode !== 'mixed' && !CONCRETE_TYPES.includes(input.mode as ConcreteMode)) {
    throw new DrillStateError(`未知练习模式：${input.mode}`)
  }

  const count = Math.min(
    Math.max(input.count ?? DEFAULT_COUNT, MIN_COUNT),
    MAX_COUNT,
  )

  // 干扰项词库池（含 scope 过滤），与题目主体解耦
  const distractorPool = applyScope(vocabularyItems(), input.scope)

  // 题目主体池
  let pool = applySpecialScope([...distractorPool], input.special ?? null)
  if (input.only_type) {
    pool = pool.filter((i) => i.itemType === input.only_type)
  }
  if (input.item_ids) {
    const byId = new Map(pool.map((i) => [i.id, i]))
    pool = input.item_ids
      .filter((id) => byId.has(id))
      .map((id) => byId.get(id) as StaticVocabularyItem)
  }

  if (!pool.length) {
    throw new DrillStateError('当前范围内没有可练习的已发布词汇')
  }

  // 主题映射（覆盖干扰项池）
  const topicMap = new Map<number, Set<string>>()
  for (const i of distractorPool) {
    topicMap.set(i.id, new Set(i.topics))
  }

  // 可复现的伪随机（seed 固定则出题稳定）
  let state = input.seed ?? Math.floor(Math.random() * 0x7fffffff)
  function rng(): number {
    // xorshift32，保证可复现且分布均匀
    state ^= state << 13
    state ^= state >>> 17
    state ^= state << 5
    state = state >>> 0
    return state / 0x100000000
  }

  function pickType(): ConcreteMode {
    if (input.mode === 'mixed') {
      return CONCRETE_TYPES[Math.floor(rng() * CONCRETE_TYPES.length)]
    }
    return input.mode as ConcreteMode
  }

  const shuffledPool = shuffle(pool, rng)

  const data = loadStudyData()
  const sessionId = nextId()
  const session: StudySession = {
    id: sessionId,
    kind: 'drill',
    scope: ({
      mode: input.mode,
      ...(input.scope ?? {}),
      special: input.special ?? null,
      only_type: input.only_type ?? null,
    }) as Record<string, unknown>,
    studyDate: todayStr(),
    status: 'in_progress',
    items: [],
    finishedAt: null,
    createdAt: new Date().toISOString(),
  }

  let position = 0
  const usedItems = new Set<number>()
  const skipped: number[] = []

  for (const item of shuffledPool) {
    if (position >= count) break
    if (usedItems.has(item.id)) continue
    const qtype = pickType()
    const question = buildQuestion(item, distractorPool, topicMap, qtype, rng)
    if (!question) {
      skipped.push(item.id)
      continue
    }
    const sessionItem = buildSessionItem(nextId(), item.id, position + 1)
    sessionItem.payload = question as unknown as Record<string, unknown>
    session.items.push(sessionItem)
    usedItems.add(item.id)
    position += 1
  }

  if (!session.items.length) {
    throw new DrillStateError('当前范围内无法生成足够干扰项的有效题目')
  }

  data.studySessions.push(session)
  mutateStudyData(() => {})

  const questions: DrillQuestionOut[] = [...session.items]
    .sort((a, b) => a.position - b.position)
    .map((si) => {
      const q = asSnapshot(si.payload)
      return {
        session_item_id: si.id,
        position: si.position,
        item_id: si.itemId,
        type: q.type,
        prompt: q.prompt,
        prompt_phonetic: q.prompt_phonetic,
        prompt_hint: q.prompt_hint,
        options: q.options,
      }
    })

  return {
    session_id: session.id,
    total: session.items.length,
    questions,
    skipped,
  }
}

// ============================================================
// 读取会话
// ============================================================

export function getDrillSession(sessionId: number): DrillSessionOut {
  const data = loadStudyData()
  const session = data.studySessions.find((s) => s.id === sessionId && s.kind === 'drill')
  if (!session) throw new DrillStateError('练习会话不存在')

  const questions: DrillQuestionOut[] = [...session.items]
    .sort((a, b) => a.position - b.position)
    .map((si) => {
      const q = asSnapshot(si.payload)
      return {
        session_item_id: si.id,
        position: si.position,
        item_id: si.itemId,
        type: q.type,
        prompt: q.prompt,
        prompt_phonetic: q.prompt_phonetic,
        prompt_hint: q.prompt_hint,
        options: q.options,
        status: si.status,
      }
    })

  return {
    session_id: session.id,
    status: session.status,
    total: session.items.length,
    questions,
  }
}

// ============================================================
// 提交答案
// ============================================================

export function submitDrillAnswer(
  sessionId: number,
  sessionItemId: number,
  clientEventId: string,
  chosen: string,
  responseMs?: number,
): DrillAnswerOut {
  const data = loadStudyData()
  const session = data.studySessions.find((s) => s.id === sessionId && s.kind === 'drill')
  if (!session) throw new DrillStateError('练习会话不存在')

  const sessionItem = session.items.find((i) => i.id === sessionItemId)
  if (!sessionItem) throw new DrillStateError('该题不属于当前练习会话')

  // 幂等：同一事件已处理过
  const existing = data.reviewLogs.find((l) => l.clientEventId === clientEventId)
  if (existing) {
    return replayAnswer(session, existing)
  }

  if (sessionItem.status === 'answered') {
    throw new DrillStateError('该题已作答，不可重复修改')
  }

  const payload = asSnapshot(sessionItem.payload)
  const correctAnswer = payload.answer
  const options = payload.options ?? []
  const validTexts = new Set(options.map((o) => o.text))
  if (!validTexts.has(chosen)) {
    throw new DrillStateError('所选答案不在本题选项中')
  }

  const isCorrect = chosen === correctAnswer

  // 复用 recordAnswer：答对 KNOWN / 答错 FORGOT，客观答错必记错词本
  recordAnswer({
    itemId: sessionItem.itemId,
    clientEventId,
    rating: isCorrect ? 'known' : 'forgot',
    gradingMode: 'auto',
    isCorrect,
    userAnswer: chosen,
    responseMs: responseMs ?? null,
    forgotCountsAsWrong: true, // 专项练习客观答错，新词也记错
  })

  // 标记已答
  sessionItem.status = 'answered'
  sessionItem.answeredAt = new Date().toISOString()
  sessionItem.payload = {
    ...payload,
    user_answer: chosen,
    correct: isCorrect,
  } as unknown as Record<string, unknown>

  const progress = sessionProgress(session)
  const finished = progress.answered >= progress.total
  if (finished) {
    session.status = 'completed'
    session.finishedAt = new Date().toISOString()
  }
  mutateStudyData(() => {})

  return {
    is_correct: isCorrect,
    correct_answer: correctAnswer,
    explanation: payload.explanation ?? null,
    progress,
    finished,
    result: finished ? buildResult(session) : null,
  }
}

function replayAnswer(session: StudySession, log: { itemId: number }): DrillAnswerOut {
  const sessionItem = session.items.find((i) => i.itemId === log.itemId && i.status === 'answered')
  const payload = sessionItem ? asSnapshot(sessionItem.payload) : null
  const progress = sessionProgress(session)
  const finished = progress.answered >= progress.total
  return {
    is_correct: payload?.correct === true,
    correct_answer: payload?.answer ?? '',
    explanation: payload?.explanation ?? null,
    progress,
    finished,
    result: finished ? buildResult(session) : null,
  }
}

// ============================================================
// 结果
// ============================================================

function buildResult(session: StudySession): DrillResultOut {
  const items = [...session.items].sort((a, b) => a.position - b.position)
  const total = items.length
  const correct = items.filter((i) => asSnapshot(i.payload).correct === true).length
  const wrong = total - correct
  const accuracy = total ? Math.round((correct / total) * 100) : 0

  // 涉及主题（去重，稳定顺序）
  const topics: string[] = []
  for (const i of items) {
    const item = getVocabularyItem(i.itemId)
    if (!item) continue
    for (const t of [...item.topics].sort()) {
      if (!topics.includes(t)) topics.push(t)
    }
  }

  // 错误词汇列表
  const wrongItems = items
    .filter((i) => asSnapshot(i.payload).correct === false)
    .map((i) => {
      const q = asSnapshot(i.payload)
      const item = getVocabularyItem(i.itemId)
      return {
        item_id: i.itemId,
        text: item ? item.displayText : '',
        user_answer: q.user_answer ?? null,
        correct_answer: q.answer ?? null,
      }
    })

  // 建议复习：错题 + 到期复习词（去重）
  const recommend: Array<{ item_id: number; text: string }> = []
  const seen = new Set<number>()
  for (const i of items) {
    if (asSnapshot(i.payload).correct === false) {
      if (!seen.has(i.itemId)) {
        seen.add(i.itemId)
        const item = getVocabularyItem(i.itemId)
        recommend.push({ item_id: i.itemId, text: item ? item.displayText : '' })
      }
    }
  }
  const today = todayStr()
  for (const s of allVocabStates()) {
    if (seen.has(s.itemId)) continue
    if (s.status !== 'new' && dueBeforeTomorrow(s.dueAt, today)) {
      const item = getVocabularyItem(s.itemId)
      if (item) {
        seen.add(s.itemId)
        recommend.push({ item_id: s.itemId, text: item.displayText })
      }
    }
  }

  return {
    total,
    correct,
    wrong,
    accuracy,
    topics,
    wrong_items: wrongItems,
    recommend_review: recommend,
    study_date: session.studyDate,
  }
}

export function getDrillResult(sessionId: number): DrillResultOut {
  const data = loadStudyData()
  const session = data.studySessions.find((s) => s.id === sessionId && s.kind === 'drill')
  if (!session) throw new DrillStateError('练习会话不存在')
  if (session.status !== 'completed') {
    throw new DrillStateError('练习结果不存在或尚未完成')
  }
  return buildResult(session)
}

export function getDrillWrongItemIds(sessionId: number): number[] {
  const data = loadStudyData()
  const session = data.studySessions.find((s) => s.id === sessionId && s.kind === 'drill')
  if (!session || session.status !== 'completed') return []
  const items = [...session.items].sort((a, b) => a.position - b.position)
  const wrongIds: number[] = []
  const seen = new Set<number>()
  for (const i of items) {
    if (asSnapshot(i.payload).correct === false && !seen.has(i.itemId)) {
      seen.add(i.itemId)
      wrongIds.push(i.itemId)
    }
  }
  return wrongIds
}

// ============================================================
// 历史记录
// ============================================================

export interface DrillHistoryItemOut {
  id: number
  status: string
  study_date: string
  mode: string
  total: number
  answered: number
  correct: number
  finished_at: string | null
  created_at: string
}

export function listDrillHistory(
  page: number,
  pageSize: number,
): { items: DrillHistoryItemOut[]; total: number } {
  const data = loadStudyData()
  const sessions = [...data.studySessions]
    .filter((s) => s.kind === 'drill')
    .sort((a, b) => b.id - a.id)

  const total = sessions.length
  const start = (page - 1) * pageSize
  const items = sessions.slice(start, start + pageSize).map((s) => {
    const progress = sessionProgress(s)
    const scope = (s.scope ?? {}) as Record<string, unknown>
    return {
      id: s.id,
      status: s.status,
      study_date: s.studyDate,
      mode: (scope.mode as string) ?? 'mixed',
      total: progress.total,
      answered: progress.answered,
      correct: progress.correct,
      finished_at: s.finishedAt,
      created_at: s.createdAt,
    }
  })

  return { items, total }
}
