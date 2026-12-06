/**
 * 真题专项练习的静态题库（纯前端版）。
 *
 * 只加载平台原创模拟题（可公开）。33 道 internal_only 个人真题材料
 * 不进入静态数据，保持范围限制、不自动发布到公开网站。
 *
 * 参考译文是否下发由 reference_translation_authorized 快照裁决：
 * 与后端 practice_session_service._resolve_item_reference 一致。
 */

import raw from '@/data/practiceQuestions.json'

export interface StaticPracticeQuestion {
  id: number
  slug: string
  title: string
  exam_type: string
  source_type: string
  exam_year: number | null
  exam_session: string | null
  topic: string
  difficulty: string
  chinese_text: string
  reference_translation: string
  reference_translation_authorized: boolean
  source_name: string
}

interface PracticeQuestionsFile {
  schemaVersion: number
  questions: StaticPracticeQuestion[]
}

const file = raw as unknown as PracticeQuestionsFile

/** 全部可公开的真题专项练习题（当前仅 12 道原创模拟题）。 */
export const practiceQuestions: StaticPracticeQuestion[] = file.questions ?? []

/** 按来源类型取题（past_exam 在纯前端版恒为空——真题未公开）。 */
export function questionsBySource(sourceType: string): StaticPracticeQuestion[] {
  return practiceQuestions.filter((q) => q.source_type === sourceType)
}

/** 按 id 取题。 */
export function getPracticeQuestion(id: number): StaticPracticeQuestion | undefined {
  return practiceQuestions.find((q) => q.id === id)
}

/** 主题字典（原创模拟题涉及的主题）。 */
export function practiceTopics(): Array<{ code: string; label: string }> {
  const map = new Map<string, string>()
  for (const q of practiceQuestions) {
    if (!map.has(q.topic)) map.set(q.topic, topicLabel(q.topic))
  }
  return Array.from(map.entries()).map(([code, label]) => ({ code, label }))
}

const TOPIC_LABELS: Record<string, string> = {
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
  economy_society: '经济社会',
}

function topicLabel(code: string): string {
  return TOPIC_LABELS[code] ?? code
}

// ============================================================
// 标签字典（与后端 core/taxonomy.py 对齐）
// ============================================================

export const EXAM_TYPE_LABELS: Record<string, string> = {
  cet4: '四级',
  cet6: '六级',
}

export const QUESTION_SOURCE_LABELS: Record<string, string> = {
  past_exam: '历年真题',
  mock: '平台原创模拟题',
  textbook_exercise: '教材配套练习',
}

export const QUESTION_DIFFICULTY_LABELS: Record<string, string> = {
  cet4_basic: '四级基础',
  cet4_advanced: '四级进阶',
  cet6_advanced: '六级进阶',
}

export const VERIFICATION_LABELS: Record<string, string> = {
  pending: '待核验',
  verified: '已核验',
  rejected: '未通过',
}

export const AUTHORIZATION_LABELS: Record<string, string> = {
  pending: '待确认',
  authorized: '已授权',
  unauthorized: '未授权',
  internal_only: '仅内部使用',
}

export const ATTEMPT_STATUS_LABELS: Record<string, string> = {
  draft: '草稿',
  submitted: '已提交',
}

const EXAM_TYPE_ORDER = ['cet4', 'cet6']
const QUESTION_SOURCE_ORDER = ['past_exam', 'mock', 'textbook_exercise']
const DIFFICULTY_ORDER = ['cet4_basic', 'cet4_advanced', 'cet6_advanced']

// 平台原创模拟题的来源/授权字段（全部 mock 题统一，来自 practice_mock.py）
const MOCK_SOURCE_DESCRIPTION =
  '本题由译练 CET 平台依据《中国文化概况（第二版）》的主题方向原创编写，' +
  '中文原文与参考译文均为平台自撰，未使用教材正文、课后练习或参考答案，' +
  '也不是历年考试真题。'
const MOCK_VERIFICATION_NOTE = '平台编辑自查：原文与译文均为自撰，事实性表述已核对通行资料。'
const MOCK_AUTHORIZATION_NOTE = '平台原创内容，版权归平台所有，可公开展示与学习使用。'

/** 平台原创模拟题的固定来源/授权字段（12 道 mock 题一致）。 */
export const MOCK_SOURCE_FIELDS = {
  verification_status: 'verified',
  authorization_status: 'authorized',
  source_url: null as string | null,
  source_description: MOCK_SOURCE_DESCRIPTION,
  verification_note: MOCK_VERIFICATION_NOTE,
  authorization_note: MOCK_AUTHORIZATION_NOTE,
}

/** 全部可练习的题目（纯前端 = 12 道 mock 题，公开题）。 */
export function publicPracticeQuestions(): StaticPracticeQuestion[] {
  return practiceQuestions
}

/** 按 id 取题（公开题）。 */
export function getPublicQuestion(id: number): StaticPracticeQuestion | undefined {
  return practiceQuestions.find((q) => q.id === id)
}

/** 按 slug 取题（公开题）。 */
export function getQuestionBySlug(slug: string): StaticPracticeQuestion | undefined {
  return practiceQuestions.find((q) => q.slug === slug)
}

/** 中文字符数（不计空白），与后端 char_count 一致。 */
function charCount(text: string): number {
  return text.replace(/\s/g, '').length
}

/** 中文预览（≤80 字截断），与后端 chinese_preview 一致。 */
function chinesePreview(text: string): string {
  const flat = text.replace(/\s/g, '')
  return flat.length <= 80 ? flat : `${flat.slice(0, 80)}…`
}

/** 静态题 → QuestionListItem（snake_case，含 label）。 */
export function toQuestionListItem(q: StaticPracticeQuestion): Record<string, unknown> {
  return {
    id: q.id,
    slug: q.slug,
    title: q.title,
    exam_type: q.exam_type,
    exam_type_label: EXAM_TYPE_LABELS[q.exam_type] ?? q.exam_type,
    source_type: q.source_type,
    source_type_label: QUESTION_SOURCE_LABELS[q.source_type] ?? q.source_type,
    exam_year: q.exam_year,
    exam_session: q.exam_session,
    topic: q.topic,
    topic_label: TOPIC_LABELS[q.topic] ?? q.topic,
    difficulty: q.difficulty,
    difficulty_label: QUESTION_DIFFICULTY_LABELS[q.difficulty] ?? q.difficulty,
    chinese_text: q.chinese_text,
    chinese_preview: chinesePreview(q.chinese_text),
    char_count: charCount(q.chinese_text),
    source_name: q.source_name,
    verification_status: MOCK_SOURCE_FIELDS.verification_status,
    verification_label: VERIFICATION_LABELS.verified,
    authorization_status: MOCK_SOURCE_FIELDS.authorization_status,
    authorization_label: AUTHORIZATION_LABELS.authorized,
    created_at: '', // 静态数据无真实入库时间，列表排序用 id 兜底
  }
}

/** 参考译文裁决（与后端 resolve_reference 对齐，仅 mock 全授权）。 */
export function resolveQuestionReference(q: StaticPracticeQuestion): {
  reference: string | null
  available: boolean
  notice: string | null
} {
  if (!(q.reference_translation || '').trim()) {
    return { reference: null, available: false, notice: '该题暂未提供参考译文。' }
  }
  if (!q.reference_translation_authorized) {
    return { reference: null, available: false, notice: '参考译文尚未获得展示授权，仅提供原文练习。' }
  }
  return { reference: q.reference_translation, available: true, notice: null }
}

/** 题目筛选字典（PracticeTaxonomy）。 */
export function buildPracticeTaxonomy(): Record<string, unknown> {
  const items = practiceQuestions

  const examCount: Record<string, number> = {}
  const sourceCount: Record<string, number> = {}
  const topicCount: Record<string, number> = {}
  const difficultyCount: Record<string, number> = {}
  const years = new Set<number>()

  for (const q of items) {
    examCount[q.exam_type] = (examCount[q.exam_type] ?? 0) + 1
    sourceCount[q.source_type] = (sourceCount[q.source_type] ?? 0) + 1
    topicCount[q.topic] = (topicCount[q.topic] ?? 0) + 1
    difficultyCount[q.difficulty] = (difficultyCount[q.difficulty] ?? 0) + 1
    if (q.exam_year) years.add(q.exam_year)
  }

  return {
    exam_types: EXAM_TYPE_ORDER.map((code) => ({
      code,
      label: EXAM_TYPE_LABELS[code] ?? code,
      count: examCount[code] ?? 0,
    })),
    source_types: QUESTION_SOURCE_ORDER.map((code) => ({
      code,
      label: QUESTION_SOURCE_LABELS[code] ?? code,
      count: sourceCount[code] ?? 0,
    })),
    topics: Object.entries(topicCount)
      .map(([code, count]) => ({ code, label: TOPIC_LABELS[code] ?? code, count }))
      .sort((a, b) => a.code.localeCompare(b.code)),
    difficulties: DIFFICULTY_ORDER.map((code) => ({
      code,
      label: QUESTION_DIFFICULTY_LABELS[code] ?? code,
      count: difficultyCount[code] ?? 0,
    })),
    years: [...years].sort((a, b) => b - a),
  }
}
