/** 词汇专项练习数据结构，与后端 app/schemas/drill.py 保持一致 */

/** 练习模式 */
export type DrillMode = 'en_to_zh' | 'zh_to_en' | 'meaning_choice' | 'collocation' | 'mixed'

/** 一个选项 */
export interface DrillOption {
  text: string
  correct: boolean
}

/** 一道题（不含正确答案） */
export interface DrillQuestion {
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

/** 开始练习请求 */
export interface DrillStartIn {
  mode: DrillMode
  scope?: {
    exam_type?: string
    topic?: string
    item_type?: string
  }
  special?: 'wrong' | 'due' | null
  only_type?: string | null
  count?: number
  seed?: number
  item_ids?: number[]
}

/** 开始练习返回 */
export interface DrillStartOut {
  session_id: number
  total: number
  questions: DrillQuestion[]
  skipped?: number[]
}

/** 练习会话（含已答状态） */
export interface DrillSessionOut {
  session_id: number
  status: string
  total: number
  questions: DrillQuestion[]
}

/** 提交答案请求 */
export interface DrillAnswerIn {
  session_item_id: number
  client_event_id: string
  chosen: string
  response_ms?: number
}

/** 进度 */
export interface DrillProgress {
  answered: number
  total: number
  correct: number
}

/** 错题条目 */
export interface DrillWrongItem {
  item_id: number
  text: string
  user_answer: string | null
  correct_answer: string | null
}

/** 建议复习词汇 */
export interface DrillRecommendItem {
  item_id: number
  text: string
}

/** 练习结果 */
export interface DrillResult {
  total: number
  correct: number
  wrong: number
  accuracy: number
  topics: string[]
  wrong_items: DrillWrongItem[]
  recommend_review: DrillRecommendItem[]
  study_date: string
}

/** 提交答案返回 */
export interface DrillAnswerOut {
  is_correct: boolean
  correct_answer: string
  explanation: string | null
  progress: DrillProgress
  finished: boolean
  result: DrillResult | null
}

/** 历史练习记录条目 */
export interface DrillHistoryItem {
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
