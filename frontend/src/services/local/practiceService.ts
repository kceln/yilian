/**
 * 题库与练习的领域服务（纯前端版）。
 *
 * 完整移植后端 practice_service.py 的三条不变量：
 * 1. 可见性：纯前端版公开题库 = 12 道平台原创 mock 题；33 道 internal_only
 *    真题与私人材料均未导出，因此 past_exam / textbook_exercise / 私人材料
 *    一律为空，不在任何公开查询路径中出现。
 * 2. 参考译文：由 resolveQuestionReference 统一裁决（mock 题全部已授权）。
 * 3. 练习记录：草稿只更新、提交即冻结；再次练习创建新记录，历史不被覆盖。
 *
 * 数据源：静态题库（practiceData）+ localStorage 练习记录（practiceAttempts）。
 */

import { loadStudyData, mutateStudyData, nextId } from './studyStore'
import {
  getQuestionBySlug,
  getPublicQuestion,
  practiceQuestions,
  publicPracticeQuestions,
  resolveQuestionReference,
  toQuestionListItem,
  buildPracticeTaxonomy,
  MOCK_SOURCE_FIELDS,
} from './practiceData'
import type { PracticeAttemptRecord } from './studyData'
import type { StaticPracticeQuestion } from './practiceData'

export class PracticeServiceError extends Error {}

export interface QuestionFiltersInput {
  keyword?: string
  exam_type?: string
  source_type?: string
  exam_year?: number
  topic?: string
  difficulty?: string
}

// ============================================================
// 题目查询
// ============================================================

function filterQuestions(filters: QuestionFiltersInput): StaticPracticeQuestion[] {
  let result = publicPracticeQuestions()

  if (filters.exam_type) result = result.filter((q) => q.exam_type === filters.exam_type)
  if (filters.source_type) result = result.filter((q) => q.source_type === filters.source_type)
  if (filters.exam_year != null) result = result.filter((q) => q.exam_year === filters.exam_year)
  if (filters.topic) result = result.filter((q) => q.topic === filters.topic)
  if (filters.difficulty) result = result.filter((q) => q.difficulty === filters.difficulty)
  if (filters.keyword) {
    const kw = filters.keyword.trim()
    if (kw) {
      result = result.filter(
        (q) =>
          q.title.includes(kw) ||
          q.chinese_text.includes(kw) ||
          q.source_name.includes(kw),
      )
    }
  }
  // 对齐后端 list_questions：created_at desc, id desc（mock 题同批入库，退化为 id desc）
  return result.sort((a, b) => b.id - a.id)
}

/** 题目分页列表。 */
export function listPracticeQuestions(
  filters: QuestionFiltersInput,
  page: number,
  pageSize: number,
): { items: Record<string, unknown>[]; total: number; pages: number } {
  const filtered = filterQuestions(filters)
  const total = filtered.length
  const pages = total ? Math.ceil(total / pageSize) : 0
  const start = (page - 1) * pageSize
  const items = filtered.slice(start, start + pageSize).map(toQuestionListItem)
  return { items, total, pages }
}

/** 题目详情（公开题，含参考译文裁决 + 我的草稿）。 */
export function getPracticeQuestionDetail(
  slug: string,
): Record<string, unknown> | null {
  const q = getQuestionBySlug(slug)
  if (!q) return null

  const ref = resolveQuestionReference(q)
  const active = getActiveDraft(q.id)
  const myCount = countMyAttempts(q.id)

  return {
    ...toQuestionListItem(q),
    source_url: MOCK_SOURCE_FIELDS.source_url,
    source_description: MOCK_SOURCE_FIELDS.source_description,
    verification_note: MOCK_SOURCE_FIELDS.verification_note,
    authorization_note: MOCK_SOURCE_FIELDS.authorization_note,
    reference_translation: ref.reference,
    reference_available: ref.available,
    reference_notice: ref.notice,
    active_attempt: active ? toAttemptOut(active) : null,
    my_attempt_count: myCount,
  }
}

// ============================================================
// 练习记录
// ============================================================

function getActiveDraft(questionId: number): PracticeAttemptRecord | null {
  const data = loadStudyData()
  const drafts = data.practiceAttempts
    .filter((a) => a.questionId === questionId && a.status === 'draft')
    .sort((a, b) => b.id - a.id)
  return drafts[0] ?? null
}

function countMyAttempts(questionId: number): number {
  const data = loadStudyData()
  return data.practiceAttempts.filter((a) => a.questionId === questionId).length
}

function toAttemptOut(a: PracticeAttemptRecord): Record<string, unknown> {
  return {
    id: a.id,
    question_id: a.questionId,
    status: a.status,
    status_label: a.status === 'submitted' ? '已提交' : '草稿',
    answer_text: a.answerText,
    answer_char_count: a.answerText.replace(/\s/g, '').length,
    started_at: a.startedAt,
    submitted_at: a.submittedAt,
    created_at: a.createdAt,
    updated_at: a.updatedAt,
  }
}

/** 开始练习：已有草稿复用，否则新建。返回 { attempt, created }。 */
export function startPracticeAttempt(
  questionSlug: string,
  answerText = '',
): { attempt: Record<string, unknown>; created: boolean } {
  const q = getQuestionBySlug(questionSlug)
  if (!q) throw new PracticeServiceError('题目不存在或尚未开放')

  const draft = getActiveDraft(q.id)
  if (draft) return { attempt: toAttemptOut(draft), created: false }

  const now = new Date().toISOString()
  const attempt: PracticeAttemptRecord = {
    id: nextId(),
    questionId: q.id,
    status: 'draft',
    answerText,
    startedAt: now,
    submittedAt: null,
    createdAt: now,
    updatedAt: now,
  }
  mutateStudyData((d) => {
    d.practiceAttempts.push(attempt)
  })
  return { attempt: toAttemptOut(attempt), created: true }
}

/** 保存草稿。 */
export function saveAttemptDraft(
  attemptId: number,
  answerText: string,
): Record<string, unknown> {
  const data = loadStudyData()
  const attempt = data.practiceAttempts.find((a) => a.id === attemptId)
  if (!attempt) throw new PracticeServiceError('练习记录不存在')
  if (attempt.status !== 'draft') {
    throw new PracticeServiceError('该练习已提交，不能继续修改；如需重练请重新开始')
  }
  attempt.answerText = answerText
  attempt.updatedAt = new Date().toISOString()
  mutateStudyData(() => {})
  return toAttemptOut(attempt)
}

/** 提交练习。 */
export function submitPracticeAttempt(
  attemptId: number,
  answerText?: string | null,
): Record<string, unknown> {
  const data = loadStudyData()
  const attempt = data.practiceAttempts.find((a) => a.id === attemptId)
  if (!attempt) throw new PracticeServiceError('练习记录不存在')
  if (attempt.status === 'submitted') {
    throw new PracticeServiceError('该练习已提交，请勿重复提交')
  }
  if (answerText != null) attempt.answerText = answerText
  if (!(attempt.answerText || '').trim()) {
    throw new PracticeServiceError('译文为空，不能提交')
  }
  attempt.status = 'submitted'
  attempt.submittedAt = new Date().toISOString()
  attempt.updatedAt = attempt.submittedAt
  mutateStudyData(() => {})
  return toAttemptOut(attempt)
}

/** 单条练习记录详情。 */
export function getPracticeAttemptDetail(
  attemptId: number,
): Record<string, unknown> | null {
  const data = loadStudyData()
  const attempt = data.practiceAttempts.find((a) => a.id === attemptId)
  if (!attempt) return null

  const q = getPublicQuestion(attempt.questionId)
  if (!q) return null

  const ref = resolveQuestionReference(q)
  return {
    attempt: toAttemptOut(attempt),
    question: toQuestionListItem(q),
    chinese_text: q.chinese_text,
    source_description: MOCK_SOURCE_FIELDS.source_description,
    reference_translation: ref.reference,
    reference_available: ref.available,
    reference_notice: ref.notice,
  }
}

/** 练习记录列表（含题目摘要）。 */
export function listPracticeAttempts(
  status: 'draft' | 'submitted' | null,
  page: number,
  pageSize: number,
): { items: Record<string, unknown>[]; total: number; pages: number } {
  const data = loadStudyData()
  let attempts = [...data.practiceAttempts].sort((a, b) => b.id - a.id)
  if (status) attempts = attempts.filter((a) => a.status === status)

  const total = attempts.length
  const pages = total ? Math.ceil(total / pageSize) : 0
  const start = (page - 1) * pageSize
  const paged = attempts.slice(start, start + pageSize)

  const items = paged.map((a) => {
    const q = getPublicQuestion(a.questionId)
    return {
      ...toAttemptOut(a),
      question_slug: q?.slug ?? '',
      question_title: q?.title ?? '',
      exam_type: q?.exam_type ?? 'cet4',
      exam_type_label: q ? (q.exam_type === 'cet6' ? '六级' : '四级') : '',
      source_type: q?.source_type ?? 'mock',
      source_type_label: q ? '平台原创模拟题' : '',
      topic: q?.topic ?? '',
      topic_label: q ? (topicLabel(q.topic)) : '',
    }
  })
  return { items, total, pages }
}

function topicLabel(code: string): string {
  const labels: Record<string, string> = {
    philosophy_religion: '哲学与宗教',
    literature: '文学',
    art: '艺术',
    education: '教育',
    science_technology: '科技',
    sports: '体育',
    traditional_festivals: '传统节日',
    food_culture: '饮食文化',
    clothing: '服饰',
    architecture: '建筑',
    tourism_cities: '旅游城市',
    world_heritage: '世界遗产',
    economy_society: '经济与社会',
  }
  return labels[code] ?? code
}

// ============================================================
// 题库首页
// ============================================================

/** 题库首页统计。 */
export function buildPracticeOverview(): Record<string, unknown> {
  const data = loadStudyData()
  const attempts = data.practiceAttempts

  const total = practiceQuestions.length
  const mockCount = practiceQuestions.filter((q) => q.source_type === 'mock').length

  const attemptsTotal = attempts.length
  const attemptsSubmitted = attempts.filter((a) => a.status === 'submitted').length

  const recent = [...attempts].sort((a, b) => b.id - a.id).slice(0, 4)

  // 推荐：优先推没练过的题，不够用最新题补足（纯前端仅 mock 题，id desc）
  const attemptedIds = new Set(attempts.map((a) => a.questionId))
  const byIdDesc = (a: StaticPracticeQuestion, b: StaticPracticeQuestion) => b.id - a.id
  const recommended = [
    ...practiceQuestions.filter((q) => !attemptedIds.has(q.id)).sort(byIdDesc),
    ...practiceQuestions.filter((q) => attemptedIds.has(q.id)).sort(byIdDesc),
  ].slice(0, 4)

  return {
    counts: {
      total_questions: total,
      past_exam: 0,
      past_exam_cet4: 0,
      past_exam_cet6: 0,
      mock: mockCount,
      textbook_exercise: 0,
      pending_verification: 0,
      internal_only: 0,
      attempts_total: attemptsTotal,
      attempts_submitted: attemptsSubmitted,
    },
    recent_attempts: recent.map((a) => {
      const q = getPublicQuestion(a.questionId)
      return {
        ...toAttemptOut(a),
        question_slug: q?.slug ?? '',
        question_title: q?.title ?? '',
        exam_type: q?.exam_type ?? 'cet4',
        exam_type_label: q ? (q.exam_type === 'cet6' ? '六级' : '四级') : '',
        source_type: q?.source_type ?? 'mock',
        source_type_label: q ? '平台原创模拟题' : '',
        topic: q?.topic ?? '',
        topic_label: q ? topicLabel(q.topic) : '',
      }
    }),
    recommended: recommended.map(toQuestionListItem),
  }
}

/** 题库筛选字典。 */
export function getPracticeTaxonomy(): Record<string, unknown> {
  return buildPracticeTaxonomy()
}

// ============================================================
// 私人材料（纯前端版恒为空）
// ============================================================

/** 私人材料使用范围声明（文案与后端 PRIVATE_MATERIAL_NOTICE 一致）。 */
export const PRIVATE_MATERIAL_NOTICE = {
  heading: '私人练习材料',
  paragraphs: [
    '以下题目由你自行提供，来自小红书 @雨来讲英语 的整理内容，整理者已同意你个人使用。',
    '题目原文的著作权属于命题方，整理者无权授权公开传播。因此这批题目不进入公开题库，只在这个入口可见，也不会出现在题目列表、年份筛选和统计数字里。',
    '年份与批次由整理者标注，未经官方核验，可能与真实考试批次不符，请勿当作官方真题引用。',
    '参考译文未获展示授权，提交后不会显示。想对照表达，可以在提交后使用 AI 批改，那里给出的建议译文会明确标注为 AI 生成。',
  ],
}

/** 私人材料列表：纯前端版未导入私人材料，恒为空。 */
export function listPrivateMaterials(): Record<string, unknown> {
  return {
    notice: PRIVATE_MATERIAL_NOTICE,
    total: 0,
    items: [],
  }
}

/** 私人材料详情：恒不存在。 */
export function getPrivateMaterial(_slug: string): null {
  return null
}
