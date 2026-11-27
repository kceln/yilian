/** 题库与练习的数据结构，与后端 app/schemas/practice.py 保持一致 */

/** 考试类型 */
export type ExamType = 'cet4' | 'cet6'

/** 题目来源：历年真题 / 平台原创模拟题 / 教材配套练习 */
export type QuestionSourceType = 'past_exam' | 'mock' | 'textbook_exercise'

/** 题目主题，与教材章节体系对齐 */
export type QuestionTopic =
  | 'philosophy_religion'
  | 'literature'
  | 'art'
  | 'education'
  | 'science_technology'
  | 'sports'
  | 'traditional_festivals'
  | 'food_culture'
  | 'clothing'
  | 'architecture'
  | 'tourism_cities'
  | 'world_heritage'
  | 'economy_society'

/** 题目难度 */
export type QuestionDifficulty = 'cet4_basic' | 'cet4_advanced' | 'cet6_advanced'

/** 出处核验状态 */
export type VerificationStatus = 'pending' | 'verified' | 'rejected'

/** 原文授权状态 */
export type AuthorizationStatus =
  | 'pending'
  | 'authorized'
  | 'unauthorized'
  | 'internal_only'

/** 练习记录状态 */
export type AttemptStatus = 'draft' | 'submitted'

/** 带数量的筛选项 */
export interface PracticeOption {
  code: string
  label: string
  count: number
}

/** GET /api/v1/practice/questions/taxonomy */
export interface PracticeTaxonomy {
  exam_types: PracticeOption[]
  source_types: PracticeOption[]
  topics: PracticeOption[]
  difficulties: PracticeOption[]
  /** 只有真实且已核验的真题才有年份；没有真题时为空数组 */
  years: number[]
}

/** 题目列表 / 卡片 */
export interface QuestionListItem {
  id: number
  slug: string
  title: string
  exam_type: ExamType
  exam_type_label: string
  source_type: QuestionSourceType
  source_type_label: string
  exam_year: number | null
  exam_session: string | null
  topic: QuestionTopic
  topic_label: string
  difficulty: QuestionDifficulty
  difficulty_label: string
  chinese_text: string
  chinese_preview: string
  char_count: number
  source_name: string
  verification_status: VerificationStatus
  verification_label: string
  authorization_status: AuthorizationStatus
  authorization_label: string
  created_at: string
}

/** 一条练习记录 */
export interface AttemptOut {
  id: number
  question_id: number
  status: AttemptStatus
  status_label: string
  answer_text: string
  answer_char_count: number
  started_at: string
  submitted_at: string | null
  created_at: string
  updated_at: string
}

/** 练习记录列表条目（带题目摘要） */
export interface AttemptListItem extends AttemptOut {
  question_slug: string
  question_title: string
  exam_type: ExamType
  exam_type_label: string
  source_type: QuestionSourceType
  source_type_label: string
  topic: QuestionTopic
  topic_label: string
}

/** GET /api/v1/practice/questions/{slug} */
export interface QuestionDetail extends QuestionListItem {
  source_url: string | null
  source_description: string
  verification_note: string | null
  authorization_note: string | null
  /** 只有获得展示授权时才有值 */
  reference_translation: string | null
  reference_available: boolean
  reference_notice: string | null
  /** 未提交的草稿 */
  active_attempt: AttemptOut | null
  my_attempt_count: number
}

/** GET /api/v1/practice/attempts/{id} */
export interface AttemptDetail {
  attempt: AttemptOut
  question: QuestionListItem
  chinese_text: string
  source_description: string
  reference_translation: string | null
  reference_available: boolean
  reference_notice: string | null
}

/** 题库首页统计 */
export interface OverviewCounts {
  total_questions: number
  past_exam: number
  past_exam_cet4: number
  past_exam_cet6: number
  mock: number
  textbook_exercise: number
  pending_verification: number
  internal_only: number
  attempts_total: number
  attempts_submitted: number
}

/** GET /api/v1/practice/overview */
export interface PracticeOverview {
  counts: OverviewCounts
  recent_attempts: AttemptListItem[]
  recommended: QuestionListItem[]
}

/** 题目列表查询参数 */
export interface QuestionListQuery {
  keyword?: string
  exam_type?: string
  source_type?: string
  exam_year?: number
  topic?: string
  difficulty?: string
  page?: number
  page_size?: number
}

/** 练习记录查询参数 */
export interface AttemptListQuery {
  status?: AttemptStatus
  page?: number
  page_size?: number
}

/** 题目列表的筛选状态（全部用字符串，空串表示不限） */
export interface QuestionFilterState {
  keyword: string
  examType: string
  sourceType: string
  examYear: string
  topic: string
  difficulty: string
}

/**
 * 私人材料的使用范围声明。
 *
 * 文案由后端下发而不是前端硬编码：这段说明和数据库里的
 * authorization_status / verification_status 是同一件事的两种表达，
 * 分散到各个页面各写一份，迟早会出现某个页面写得比实际授权更宽松。
 */
export interface PrivateMaterialNotice {
  heading: string
  paragraphs: string[]
}

/** 私人材料列表：说明 + 条目 */
export interface PrivateQuestionListPayload {
  notice: PrivateMaterialNotice
  total: number
  items: QuestionListItem[]
}

/** 私人材料详情：说明 + 题目（参考译文同样受授权控制） */
export interface PrivateQuestionDetailPayload {
  notice: PrivateMaterialNotice
  question: QuestionDetail
}
