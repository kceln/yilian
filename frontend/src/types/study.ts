/** 学习与复习数据结构，与后端 app/schemas/study.py 保持一致 */

/** 评分：不认识 / 模糊 / 认识 */
export type Rating = 'forgot' | 'fuzzy' | 'known'

/** 掌握状态 */
export type MasteryStatus = 'new' | 'learning' | 'unfamiliar' | 'familiar' | 'mastered'

/** 学习中心首页统计 */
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

/** 学习设置 */
export interface StudySettings {
  target_exam_type: string
  daily_new_limit: number
  daily_review_limit: number
}

/** 背诵范围 */
export interface ReciteScope {
  exam_type?: string
  topic?: string
  item_type?: string
}

/** 背诵会话开始请求 */
export interface SessionStartIn {
  kind?: string
  scope?: ReciteScope
  count?: number
}

/** 背诵卡片题面 */
export interface RecitePrompt {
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

/** 会话摘要 */
export interface SessionSummary {
  id: number
  kind: string
  status: string
  total: number
  answered: number
  correct: number
}

/** 开始会话返回 */
export interface SessionStartOut {
  session: SessionSummary
  current: RecitePrompt | null
  today_new_learned: number
  today_new_target: number
  remaining: number
  resumed: boolean
}

/** 提交答案请求 */
export interface AnswerIn {
  session_item_id: number
  client_event_id: string
  rating: Rating
  response_ms?: number
}

/** 词条状态 */
export interface ItemStateOut {
  status: MasteryStatus
  status_label: string
  step: number
  interval_days: number
  due_at: string | null
  due_date: string | null
  lapse_count: number
  consecutive_correct: number
}

/** 会话进度 */
export interface SessionProgress {
  answered: number
  total: number
  correct: number
}

/** 本组结果 */
export interface SessionResultOut {
  total: number
  known: number
  fuzzy: number
  forgot: number
  mastered_new: number
  study_date: string
}

/** 提交答案返回 */
export interface AnswerOut {
  rating: Rating
  rating_label: string
  is_correct: boolean
  item_state: ItemStateOut
  progress: SessionProgress
  finished: boolean
  next: RecitePrompt | null
  result: SessionResultOut | null
}

/** 历史会话 */
export interface SessionListItem {
  id: number
  kind: string
  status: string
  study_date: string
  total: number
  answered: number
  correct: number
  finished_at: string | null
  created_at: string
}

/** 错词本条目 */
export interface WrongBookItem {
  item_id: number
  display_text: string
  item_type: string
  status: MasteryStatus
  status_label: string
  step: number
  wrong_count: number
  last_wrong_at: string | null
  due_at: string | null
}

/** 待复习 / 已掌握 / 模糊列表条目 */
export interface VocabularyListBucket {
  item_id: number
  display_text: string
  item_type: string
  status: MasteryStatus
  status_label: string
  step: number
  due_at: string | null
  due_date: string | null
  wrong_count: number
  last_reviewed_at: string | null
}

/** 错词强化中心条目 */
export interface WrongBookDetailItem {
  item_id: number
  display_text: string
  meaning: string
  item_type: string
  status: MasteryStatus
  status_label: string
  step: number
  wrong_count: number
  last_wrong_at: string | null
  due_at: string | null
  due_date: string | null
  topics: string[]
  exam_types: string[]
}

/** 错词本统计 */
export interface WrongBookStats {
  total: number
  today_new: number
  to_remaster: number
  remastered: number
}

/** 错词强化中心聚合 */
export interface WrongBookCenter {
  stats: WrongBookStats
  items: WrongBookDetailItem[]
  total: number
}

/** 薄弱词汇条目 */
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
