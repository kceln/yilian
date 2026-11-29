/** 真题专项练习数据结构，与后端 app/schemas/practice_session.py 保持一致 */

/** 自评 */
export type PracticeSelfRating = 'mastered' | 'understood' | 'need_review'

/** 开始专项练习请求 */
export interface PracticeSessionStartIn {
  exam_type?: string | null
  source_type?: string
  topic?: string | null
  exam_year?: number | null
  exam_session?: string | null
  mode?: string
  count?: number
  seed?: number
  question_ids?: number[] | null
}

/** 一题题面 */
export interface PracticeSessionItemOut {
  session_item_id: number
  position: number
  question_id: number
  title: string
  exam_type: string
  source_type: string
  exam_year: number | null
  exam_session: string | null
  topic: string
  chinese_text: string
  source_name: string
  draft: string
  status: string
  self_rating: string | null
  submitted: boolean
  reference_translation: string | null
  reference_available: boolean
  reference_notice: string | null
}

/** 会话详情 */
export interface PracticeSessionOut {
  session_id: number
  exam_type: string | null
  source_type: string
  topic: string | null
  scope: Record<string, unknown> | null
  mode: string
  total: number
  status: string
  answered: number
  items: PracticeSessionItemOut[]
}

/** 提交结果 */
export interface PracticeSubmitOut {
  session_item_id: number
  status: string
  self_rating: string | null
  submitted_at: string | null
}

/** 结果页的一题 */
export interface PracticeResultEntry {
  session_item_id: number
  position: number
  question_id: number
  title: string
  chinese_text: string
  reference_translation: string | null
  reference_available: boolean
  reference_notice: string | null
  user_translation: string
  self_rating: string | null
  status: string
  exam_type: string
  source_type: string
  exam_year: number | null
  exam_session: string | null
  topic: string
  source_name: string
}

/** 会话结果 */
export interface PracticeResultOut {
  session_id: number
  exam_type: string | null
  source_type: string
  status: string
  total: number
  answered: number
  entries: PracticeResultEntry[]
}

/** 历史记录列表条目 */
export interface PracticeSessionListItem {
  session_id: number
  exam_type: string | null
  source_type: string
  topic: string | null
  scope: Record<string, unknown> | null
  mode: string
  total: number
  answered: number
  status: string
  created_at: string
  finished_at: string | null
  question_ids: number[]
}

/** 真题练习统计 */
export interface PracticeStatsOut {
  total_submitted: number
  today_submitted: number
  cet4_submitted: number
  cet6_submitted: number
  completed_sessions: number
  unpublished_past_exam: number
  recent_sessions: Array<{
    session_id: number
    exam_type: string | null
    source_type: string
    status: string
    total: number
    created_at: string
  }>
}
