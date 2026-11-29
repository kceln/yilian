/** 句子级翻译练习数据结构，与后端 app/schemas/sentence_practice.py 保持一致 */

/** 翻译方向 */
export type SentenceDirection = 'en_to_zh' | 'zh_to_en'

/** 自评 */
export type SentenceSelfRating = 'mastered' | 'understood' | 'need_review'

/** 一句的重点词汇提示 */
export interface SentenceVocabHint {
  item_id: number
  text: string
  meaning: string
  part_of_speech: string | null
  item_type: string
}

/** 开始句子练习请求 */
export interface SentenceStartIn {
  direction: SentenceDirection
  exam_type?: string | null
  topic?: string | null
  source_type?: string | null
  mode?: string
  count?: number
  seed?: number
  sentence_ids?: number[] | null
}

/** 一句题面（不含参考译文） */
export interface SentenceItemOut {
  session_item_id: number
  position: number
  sentence_id: number
  prompt: string
  vocab_hints: SentenceVocabHint[]
  draft: string
  status: string
  self_rating: string | null
  submitted: boolean
  reference_translation: string | null
}

/** 会话详情 */
export interface SentenceSessionOut {
  session_id: number
  direction: string
  mode: string
  scope: Record<string, string> | null
  total: number
  status: string
  answered: number
  items: SentenceItemOut[]
}

/** 提交结果 */
export interface SentenceSubmissionOut {
  session_item_id: number
  status: string
  self_rating: string | null
  submitted_at: string | null
}

/** 结果页的一句 */
export interface SentenceResultEntry {
  session_item_id: number
  position: number
  sentence_id: number
  english_text: string
  chinese_text: string
  reference_translation: string
  user_translation: string
  self_rating: string | null
  status: string
  vocab_hints: SentenceVocabHint[]
  explanation: string | null
  article_title: string
  source_label: string
}

/** 会话结果 */
export interface SentenceResultOut {
  session_id: number
  direction: string
  status: string
  total: number
  answered: number
  entries: SentenceResultEntry[]
}

/** 历史记录列表条目 */
export interface SentenceSessionListItem {
  session_id: number
  direction: string
  status: string
  mode: string
  scope: Record<string, string> | null
  total: number
  answered: number
  created_at: string
  finished_at: string | null
  sentence_ids: number[]
}

/** 句子练习统计 */
export interface SentenceStatsOut {
  total_submitted: number
  today_submitted: number
  need_review: number
  recent_sessions: Array<{
    session_id: number
    direction: string
    status: string
    total: number
    created_at: string
  }>
}
