/**
 * 真题专项练习本地会话服务（纯前端版）。
 *
 * 完整移植后端 practice_session_service.py 的组卷、出题、草稿、提交、
 * 结果、历史、统计逻辑，数据存 localStorage。
 *
 * 关键不变量：
 * 1. 题库 = 平台原创模拟题（可公开）。33 道 internal_only 真题不进入，
 *    因此 `source_type=past_exam` 时池为空，提示「当前没有可练习的题目」。
 * 2. 只追加不覆盖：每次组卷都是新会话，重练生成独立 session。
 * 3. 草稿可更新、提交即冻结。
 * 4. 参考译文受 reference_translation_authorized 快照裁决。
 */

import {
  loadStudyData,
  mutateStudyData,
  nextId,
} from './studyStore'
import {
  questionsBySource,
  getPracticeQuestion,
  type StaticPracticeQuestion,
} from './practiceData'
import type {
  PracticeSessionRecord,
  PracticeSessionItemRecord,
} from './studyData'

export class PracticeSessionError extends Error {}

export interface PracticeStartInput {
  exam_type?: string | null
  source_type?: string
  topic?: string | null
  mode?: string
  count?: number
  seed?: number
  question_ids?: number[] | null
}

function xorshift(seed: number): () => number {
  let s = seed >>> 0 || 1
  return () => {
    s ^= s << 13
    s >>>= 0
    s ^= s >> 17
    s ^= s << 5
    s >>>= 0
    return s / 0xffffffff
  }
}

/** 参考译文裁决（与后端 _resolve_item_reference 一致）。 */
function resolveReference(item: PracticeSessionItemRecord): {
  reference: string | null
  available: boolean
  notice: string | null
} {
  if (!(item.referenceTranslation || '').trim()) {
    return { reference: null, available: false, notice: '该题暂未提供参考译文。' }
  }
  if (!item.referenceTranslationAuthorized) {
    return { reference: null, available: false, notice: '参考译文尚未获得展示授权，仅提供原文练习。' }
  }
  return { reference: item.referenceTranslation, available: true, notice: null }
}

function itemToOut(
  item: PracticeSessionItemRecord,
): Record<string, unknown> {
  const submitted = item.status === 'submitted'
  const { reference, available, notice } = resolveReference(item)
  return {
    session_item_id: item.id,
    position: item.position,
    question_id: item.questionId,
    title: item.title,
    exam_type: item.examType,
    source_type: item.sourceType,
    exam_year: item.examYear,
    exam_session: item.examSession,
    topic: item.topic,
    chinese_text: item.chineseText,
    source_name: item.sourceName,
    draft: item.userTranslation,
    status: item.status,
    self_rating: item.selfRating,
    submitted,
    reference_translation: submitted ? reference : null,
    reference_available: available,
    reference_notice: notice,
  }
}

export function startPracticeSession(input: PracticeStartInput): Record<string, unknown> {
  const sourceType = input.source_type ?? 'past_exam'
  const mode = input.mode ?? 'sequential'
  const count = input.count ?? 10

  let pool = questionsBySource(sourceType)
  if (input.exam_type) pool = pool.filter((q) => q.exam_type === input.exam_type)
  if (input.topic) pool = pool.filter((q) => q.topic === input.topic)

  if (input.question_ids && input.question_ids.length) {
    const byId = new Map(pool.map((q) => [q.id, q]))
    pool = input.question_ids
      .filter((id) => byId.has(id))
      .map((id) => byId.get(id) as StaticPracticeQuestion)
  } else if (mode === 'sequential') {
    pool = pool.slice(0, count)
  } else {
    const rng = xorshift(input.seed ?? Date.now())
    const indices = pool.map((_, i) => i).sort(() => rng() - 0.5)
    pool = indices.slice(0, Math.min(count, pool.length)).map((i) => pool[i])
  }

  if (!pool.length) {
    throw new PracticeSessionError('当前筛选条件下没有可练习的题目')
  }

  const sessionId = nextId()
  const now = new Date().toISOString()
  const session: PracticeSessionRecord = {
    id: sessionId,
    examType: input.exam_type ?? null,
    sourceType,
    topic: input.topic ?? null,
    scope: {
      exam_type: input.exam_type ?? null,
      source_type: sourceType,
      topic: input.topic ?? null,
      mode,
    },
    mode,
    total: pool.length,
    status: 'in_progress',
    finishedAt: null,
    createdAt: now,
    items: pool.map((q, position) => ({
      id: nextId(),
      position,
      questionId: q.id,
      title: q.title,
      examType: q.exam_type,
      sourceType: q.source_type,
      examYear: q.exam_year,
      examSession: q.exam_session,
      topic: q.topic,
      chineseText: q.chinese_text,
      sourceName: q.source_name,
      referenceTranslation: q.reference_translation,
      referenceTranslationAuthorized: q.reference_translation_authorized,
      userTranslation: '',
      selfRating: null,
      status: 'draft',
      submittedAt: null,
    })),
  }

  mutateStudyData((d) => {
    d.practiceSessions.push(session)
  })

  return {
    session_id: sessionId,
    exam_type: session.examType,
    source_type: session.sourceType,
    topic: session.topic,
    scope: session.scope,
    mode: session.mode,
    total: session.total,
    status: session.status,
    answered: 0,
    items: session.items.map(itemToOut),
  }
}

function getSession(sessionId: number): PracticeSessionRecord {
  const data = loadStudyData()
  const session = data.practiceSessions.find((s) => s.id === sessionId)
  if (!session) throw new PracticeSessionError('会话不存在')
  return session
}

export function getPracticeSession(sessionId: number): Record<string, unknown> {
  const session = getSession(sessionId)
  const answered = session.items.filter((i) => i.status === 'submitted').length
  return {
    session_id: session.id,
    exam_type: session.examType,
    source_type: session.sourceType,
    topic: session.topic,
    scope: session.scope,
    mode: session.mode,
    total: session.total,
    status: session.status,
    answered,
    items: session.items.map(itemToOut),
  }
}

export function savePracticeDraft(
  sessionId: number,
  sessionItemId: number,
  translation: string,
): Record<string, unknown> {
  const session = getSession(sessionId)
  const item = session.items.find((i) => i.id === sessionItemId)
  if (!item) throw new PracticeSessionError('该题不属于当前会话')
  if (item.status === 'submitted') {
    throw new PracticeSessionError('该题已提交，不能继续修改；如需重练请重新开始')
  }
  item.userTranslation = translation
  mutateStudyData(() => {})
  return {
    session_item_id: item.id,
    status: item.status,
    self_rating: item.selfRating,
    submitted_at: item.submittedAt,
  }
}

export function submitPractice(
  sessionId: number,
  sessionItemId: number,
  translation: string | null,
  selfRating: 'mastered' | 'understood' | 'need_review',
): Record<string, unknown> {
  const session = getSession(sessionId)
  const item = session.items.find((i) => i.id === sessionItemId)
  if (!item) throw new PracticeSessionError('该题不属于当前会话')
  if (item.status === 'submitted') {
    throw new PracticeSessionError('该题已提交，请勿重复提交')
  }
  if (translation !== null) item.userTranslation = translation
  if (!(item.userTranslation || '').trim()) {
    throw new PracticeSessionError('译文为空，不能提交')
  }
  item.selfRating = selfRating
  item.status = 'submitted'
  item.submittedAt = new Date().toISOString()

  // 全部提交后标记完成
  const answered = session.items.filter((i) => i.status === 'submitted').length
  if (answered >= session.total && session.status === 'in_progress') {
    session.status = 'completed'
    session.finishedAt = new Date().toISOString()
  }

  mutateStudyData(() => {})
  return {
    session_item_id: item.id,
    status: item.status,
    self_rating: item.selfRating,
    submitted_at: item.submittedAt,
  }
}

export function getPracticeResult(sessionId: number): Record<string, unknown> {
  const session = getSession(sessionId)
  const entries = session.items
    .filter((i) => i.status === 'submitted')
    .map((i) => {
      const { reference, available, notice } = resolveReference(i)
      return {
        session_item_id: i.id,
        position: i.position,
        question_id: i.questionId,
        title: i.title,
        chinese_text: i.chineseText,
        reference_translation: reference,
        reference_available: available,
        reference_notice: notice,
        user_translation: i.userTranslation,
        self_rating: i.selfRating,
        status: i.status,
        exam_type: i.examType,
        source_type: i.sourceType,
        exam_year: i.examYear,
        exam_session: i.examSession,
        topic: i.topic,
        source_name: i.sourceName,
      }
    })
  return {
    session_id: session.id,
    exam_type: session.examType,
    source_type: session.sourceType,
    status: session.status,
    total: session.total,
    answered: entries.length,
    entries,
  }
}

export function listPracticeSessions(page: number, pageSize: number): {
  items: Record<string, unknown>[]
  total: number
} {
  const data = loadStudyData()
  const sessions = [...data.practiceSessions].sort((a, b) => b.id - a.id)
  const total = sessions.length
  const paged = sessions.slice((page - 1) * pageSize, page * pageSize)
  const items = paged.map((s) => {
    const answered = s.items.filter((i) => i.status === 'submitted').length
    const ordered = [...s.items].sort((a, b) => a.position - b.position)
    return {
      session_id: s.id,
      exam_type: s.examType,
      source_type: s.sourceType,
      topic: s.topic,
      scope: s.scope,
      mode: s.mode,
      total: s.total,
      answered,
      status: s.status,
      created_at: s.createdAt,
      finished_at: s.finishedAt,
      question_ids: ordered.map((i) => i.questionId),
    }
  })
  return { items, total }
}

export function practiceStats(): Record<string, unknown> {
  const data = loadStudyData()
  const today = new Date().toISOString().slice(0, 10)

  let totalSubmitted = 0
  let todaySubmitted = 0
  let cet4Submitted = 0
  let cet6Submitted = 0
  for (const s of data.practiceSessions) {
    for (const i of s.items) {
      if (i.status !== 'submitted') continue
      totalSubmitted += 1
      if (i.submittedAt && i.submittedAt.slice(0, 10) === today) todaySubmitted += 1
      if (i.examType === 'cet4') cet4Submitted += 1
      else if (i.examType === 'cet6') cet6Submitted += 1
    }
  }

  const completedSessions = data.practiceSessions.filter(
    (s) => s.status === 'completed',
  ).length

  const recentSessions = [...data.practiceSessions]
    .sort((a, b) => b.id - a.id)
    .slice(0, 3)
    .map((s) => ({
      session_id: s.id,
      exam_type: s.examType,
      source_type: s.sourceType,
      status: s.status,
      total: s.total,
      created_at: s.createdAt,
    }))

  return {
    total_submitted: totalSubmitted,
    today_submitted: todaySubmitted,
    cet4_submitted: cet4Submitted,
    cet6_submitted: cet6Submitted,
    completed_sessions: completedSessions,
    unpublished_past_exam: 0,
    recent_sessions: recentSessions,
  }
}

export { getPracticeQuestion }
