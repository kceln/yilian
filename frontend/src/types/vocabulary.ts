/** 词汇库内容数据结构，与后端 app/schemas/vocabulary.py 保持一致 */

/** 词汇主题（词汇库专属，10 值） */
export type VocabularyTopic =
  | 'traditional_culture'
  | 'traditional_festivals'
  | 'food_culture'
  | 'architecture'
  | 'history'
  | 'education'
  | 'science_technology'
  | 'economy'
  | 'ecology_environment'
  | 'social_life'

/** 词性 */
export type PartOfSpeech =
  | 'n'
  | 'v'
  | 'adj'
  | 'adv'
  | 'prep'
  | 'conj'
  | 'pron'
  | 'num'
  | 'art'
  | 'interj'
  | 'aux'

/** 条目类型 */
export type VocabularyItemType = 'word' | 'phrase'

/** 难度 */
export type VocabularyDifficulty = 'basic' | 'intermediate' | 'advanced'

/** 带数量的筛选项 */
export interface VocabularyOption {
  code: string
  label: string
  count: number
}

/** GET /api/v1/vocabulary/taxonomy */
export interface VocabularyTaxonomy {
  topics: VocabularyOption[]
  exam_types: VocabularyOption[]
  parts_of_speech: VocabularyOption[]
  item_types: VocabularyOption[]
  difficulties: VocabularyOption[]
}

/** 一条释义 */
export interface VocabularySense {
  part_of_speech: PartOfSpeech | null
  part_of_speech_label: string | null
  meaning_cn: string
  usage_note: string | null
}

/** 一条例句 */
export interface VocabularyExample {
  english_text: string
  chinese_text: string
  target_text: string
  target_start: number
  target_end: number
}

/** 一条常见搭配 */
export interface VocabularyCollocation {
  item_id: number
  text: string
  phrase_type: string | null
  phrase_type_label: string | null
  meaning_cn: string
}

/** 我的学习状态 */
export interface MyVocabularyState {
  status: string
  status_label: string
  step: number
  interval_days: number
  due_date: string | null
  lapse_count: number
  consecutive_correct: number
}

/** 词汇列表项 */
export interface VocabularyListItem {
  id: number
  item_type: VocabularyItemType
  item_type_label: string
  display_text: string
  phonetic_br: string | null
  phonetic_us: string | null
  senses: VocabularySense[]
  difficulty: VocabularyDifficulty
  difficulty_label: string
  topics: VocabularyTopic[]
  topic_labels: string[]
  exam_types: string[]
  exam_type_labels: string[]
  source_kinds: string[]
  source_kind_labels: string[]
  example_count: number
  collocation_count: number
  exam_count: number
  primary_meaning: string
}

/** 词汇详情 */
export interface VocabularyDetail extends VocabularyListItem {
  examples: VocabularyExample[]
  collocations: VocabularyCollocation[]
  source_name: string | null
  source_description: string | null
  my_state: MyVocabularyState | null
}

/** 词汇列表查询参数 */
export interface VocabularyListQuery {
  keyword?: string
  exam_type?: string
  topic?: string
  part_of_speech?: string
  item_type?: string
  difficulty?: string
  page?: number
  page_size?: number
}

/** 词汇列表筛选状态 */
export interface VocabularyFilterState {
  keyword: string
  examType: string
  topic: string
  partOfSpeech: string
  itemType: string
  difficulty: string
}
