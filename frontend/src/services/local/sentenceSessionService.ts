/**
 * 句子翻译练习本地会话服务（纯前端版，方案 B：弱化）。
 *
 * 决策背景：句子翻译练习依赖「已发布文章中英文对照句」，而现有 19 篇文章里
 * 16 篇是受版权保护的教材正文、3 篇原创，句子内容存在版权风险，不能自动公开。
 * 因此线上版句子池为空——`start` 抛出「当前没有可练习的句子」，
 * 但保留完整会话流程框架（start/session/saveDraft/submit/result/history/stats），
 * 待将来补充获得授权的句子数据后即可无缝启用，无需改动视图层。
 */

import {
  loadStudyData,
  mutateStudyData,
  nextId,
} from './studyStore'
import type { SentenceSessionRecord } from './studyData'

export class SentenceSessionError extends Error {}

export interface SentenceStartInput {
  direction: 'en_to_zh' | 'zh_to_en'
  exam_type?: string | null
  topic?: string | null
  source_type?: string | null
  mode?: string
  count?: number
  seed?: number
  sentence_ids?: number[] | null
}

/** 可练习句子池。当前为空（无获授权的公开句子），保留结构供将来扩展。 */
function eligibleSentences(): Array<Record<string, unknown>> {
  // 方案 B：暂无获授权的公开句子数据，句子池为空。
  return []
}

function itemToOut(
  item: SentenceSessionRecord['items'][number],
  direction: 'en_to_zh' | 'zh_to_en',
): Record<string, unknown> {
  const submitted = item.status === 'submitted'
  const prompt = direction === 'en_to_zh' ? item.englishText : item.chineseText
  const referenceTranslation =
    direction === 'en_to_zh' ? item.chineseText : item.englishText
  return {
    session_item_id: item.id,
    position: item.position,
    sentence_id: item.sentenceId,
    prompt,
    vocab_hints: item.vocabHints,
    draft: item.userTranslation,
    status: item.status,
    self_rating: item.selfRating,
    submitted,
    reference_translation: submitted ? referenceTranslation : null,
  }
}

export function startSentenceSession(
  input: SentenceStartInput,
): Record<string, unknown> {
  const pool = eligibleSentences()
  if (!pool.length) {
    throw new SentenceSessionError('当前没有可练习的句子')
  }

  const mode = input.mode ?? 'random'
  const count = input.count ?? 10
  let picked: Array<Record<string, unknown>>
  if (input.sentence_ids && input.sentence_ids.length) {
    const byId = new Map(pool.map((s) => [s.sentence_id as number, s]))
    picked = input.sentence_ids
      .filter((id) => byId.has(id))
      .map((id) => byId.get(id) as Record<string, unknown>)
  } else if (mode === 'sequential') {
    picked = pool.slice(0, count)
  } else {
    picked = pool.slice(0, Math.min(count, pool.length))
  }

  const sessionId = nextId()
  const now = new Date().toISOString()
  const session: SentenceSessionRecord = {
    id: sessionId,
    direction: input.direction,
    mode,
    scope: {
      exam_type: input.exam_type ?? null,
      topic: input.topic ?? null,
      source_type: input.source_type ?? null,
      mode,
    },
    total: picked.length,
    status: 'in_progress',
    finishedAt: null,
    createdAt: now,
    items: picked.map((s, position) => ({
      id: nextId(),
      position,
      sentenceId: s.sentence_id as number,
      englishText: s.english_text as string,
      chineseText: s.chinese_text as string,
      explanation: (s.explanation as string | null) ?? null,
      articleTitle: s.article_title as string,
      sourceLabel: s.source_label as string,
      vocabHints: (s.vocab_hints as SentenceSessionRecord['items'][number]['vocabHints']) ?? [],
      userTranslation: '',
      selfRating: null,
      status: 'draft',
      submittedAt: null,
    })),
  }

  mutateStudyData((d) => {
    d.sentenceSessions.push(session)
  })

  return {
    session_id: sessionId,
    direction: session.direction,
    mode: session.mode,
    scope: session.scope,
    total: session.total,
    status: session.status,
    answered: 0,
    items: session.items.map((i) => itemToOut(i, session.direction)),
  }
}

function getSession(sessionId: number): SentenceSessionRecord {
  const data = loadStudyData()
  const session = data.sentenceSessions.find((s) => s.id === sessionId)
  if (!session) throw new SentenceSessionError('会话不存在')
  return session
}

export function getSentenceSession(sessionId: number): Record<string, unknown> {
  const session = getSession(sessionId)
  const answered = session.items.filter((i) => i.status === 'submitted').length
  return {
    session_id: session.id,
    direction: session.direction,
    mode: session.mode,
    scope: session.scope,
    total: session.total,
    status: session.status,
    answered,
    items: session.items.map((i) => itemToOut(i, session.direction)),
  }
}

export function saveSentenceDraft(
  sessionId: number,
  sessionItemId: number,
  translation: string,
): Record<string, unknown> {
  const session = getSession(sessionId)
  const item = session.items.find((i) => i.id === sessionItemId)
  if (!item) throw new SentenceSessionError('该句不属于当前会话')
  if (item.status === 'submitted') {
    throw new SentenceSessionError('该句已提交，不能继续修改；如需重练请重新开始')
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

export function submitSentence(
  sessionId: number,
  sessionItemId: number,
  translation: string | null,
  selfRating: 'mastered' | 'understood' | 'need_review',
): Record<string, unknown> {
  const session = getSession(sessionId)
  const item = session.items.find((i) => i.id === sessionItemId)
  if (!item) throw new SentenceSessionError('该句不属于当前会话')
  if (item.status === 'submitted') {
    throw new SentenceSessionError('该句已提交，请勿重复提交')
  }
  if (translation !== null) item.userTranslation = translation
  if (!(item.userTranslation || '').trim()) {
    throw new SentenceSessionError('译文为空，不能提交')
  }
  item.selfRating = selfRating
  item.status = 'submitted'
  item.submittedAt = new Date().toISOString()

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

export function getSentenceResult(sessionId: number): Record<string, unknown> {
  const session = getSession(sessionId)
  const entries = session.items
    .filter((i) => i.status === 'submitted')
    .map((i) => ({
      session_item_id: i.id,
      position: i.position,
      sentence_id: i.sentenceId,
      english_text: i.englishText,
      chinese_text: i.chineseText,
      reference_translation:
        session.direction === 'en_to_zh' ? i.chineseText : i.englishText,
      user_translation: i.userTranslation,
      self_rating: i.selfRating,
      status: i.status,
      vocab_hints: i.vocabHints,
      explanation: i.explanation,
      article_title: i.articleTitle,
      source_label: i.sourceLabel,
    }))
  return {
    session_id: session.id,
    direction: session.direction,
    status: session.status,
    total: session.total,
    answered: entries.length,
    entries,
  }
}

export function listSentenceSessions(page: number, pageSize: number): {
  items: Record<string, unknown>[]
  total: number
} {
  const data = loadStudyData()
  const sessions = [...data.sentenceSessions].sort((a, b) => b.id - a.id)
  const total = sessions.length
  const paged = sessions.slice((page - 1) * pageSize, page * pageSize)
  const items = paged.map((s) => {
    const answered = s.items.filter((i) => i.status === 'submitted').length
    const ordered = [...s.items].sort((a, b) => a.position - b.position)
    return {
      session_id: s.id,
      direction: s.direction,
      status: s.status,
      mode: s.mode,
      scope: s.scope,
      total: s.total,
      answered,
      created_at: s.createdAt,
      finished_at: s.finishedAt,
      sentence_ids: ordered.map((i) => i.sentenceId),
    }
  })
  return { items, total }
}

export function sentenceStats(): Record<string, unknown> {
  const data = loadStudyData()
  const today = new Date().toISOString().slice(0, 10)

  let totalSubmitted = 0
  let todaySubmitted = 0
  let needReview = 0
  for (const s of data.sentenceSessions) {
    for (const i of s.items) {
      if (i.status !== 'submitted') continue
      totalSubmitted += 1
      if (i.submittedAt && i.submittedAt.slice(0, 10) === today) todaySubmitted += 1
      if (i.selfRating === 'need_review') needReview += 1
    }
  }

  const recentSessions = [...data.sentenceSessions]
    .sort((a, b) => b.id - a.id)
    .slice(0, 3)
    .map((s) => ({
      session_id: s.id,
      direction: s.direction,
      status: s.status,
      total: s.total,
      created_at: s.createdAt,
    }))

  return {
    total_submitted: totalSubmitted,
    today_submitted: todaySubmitted,
    need_review: needReview,
    recent_sessions: recentSessions,
  }
}
