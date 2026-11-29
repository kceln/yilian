/** 内容管理后台数据结构，与后端 app/schemas/admin.py 保持一致 */

/** 审核状态 */
export type ContentReviewStatus = 'draft' | 'pending' | 'approved' | 'rejected'

/** 发布状态（列表筛选用） */
export type PublishedState = 'published' | 'unpublished' | 'never'

/** 管理侧释义 */
export interface AdminSense {
  id?: number | null
  part_of_speech: string | null
  meaning_cn: string
  usage_note: string | null
}

/** 管理侧例句 */
export interface AdminExample {
  id?: number | null
  english_text: string
  chinese_text: string
  target_text: string
  target_start: number
  target_end: number
}

/** 管理列表行 */
export interface AdminVocabularyListItem {
  id: number
  item_type: string
  display_text: string
  difficulty: string
  review_status: ContentReviewStatus
  is_published: boolean
  created_via: string
  topics: string[]
  exam_types: string[]
  sense_count: number
  example_count: number
  reviewed_at: string | null
  published_at: string | null
  unpublished_at: string | null
}

/** 管理侧详情（含完整释义、例句、来源） */
export interface AdminVocabularyDetail extends AdminVocabularyListItem {
  phonetic_br: string | null
  phonetic_us: string | null
  phrase_type: string | null
  senses: AdminSense[]
  examples: AdminExample[]
  source_name: string | null
  source_description: string | null
  source_kind: string | null
}

/** 管理后台首页统计 */
export interface AdminVocabularyStats {
  total: number
  draft: number
  pending: number
  approved: number
  rejected: number
  published: number
  unpublished: number
  word_count: number
  phrase_count: number
}

/** 来源列表项 */
export interface AdminSource {
  id: number
  kind: string
  name: string
  verification_status: string
  authorization_status: string
  is_active: boolean
  item_count: number
}

/** 审核日志项 */
export interface AdminAuditLog {
  id: number
  item_id: number | null
  admin_username: string
  action: string
  note: string | null
  before_snapshot: string | null
  after_snapshot: string | null
  created_at: string
}

/** 管理员信息 */
export interface AdminLoginInfo {
  username: string
  role: string
}

/** 批量发布预览结果 */
export interface AdminBatchPreview {
  count: number
  ids: number[]
}

/** 词汇管理列表查询参数 */
export interface AdminVocabularyQuery {
  keyword?: string
  item_type?: string
  topic?: string
  exam_type?: string
  review_status?: string
  published_state?: string
  page?: number
  page_size?: number
}

/** 编辑词条请求体 */
export interface AdminItemEditIn {
  headword?: string | null
  phonetic_br?: string | null
  phonetic_us?: string | null
  difficulty?: string | null
  senses?: AdminSense[] | null
  examples?: AdminExample[] | null
  topics?: string[] | null
  exam_types?: string[] | null
  note?: string | null
}
