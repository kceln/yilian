/**
 * 静态词汇内容数据的结构（纯前端版，打包进构建产物，不写 localStorage）。
 *
 * 与后端 vocabulary 数据模型对齐，但只保留线上需要的字段：
 * 词条、词组、释义、例句、主题、考试级别、常见搭配。
 * 不含任何来源登记/审核状态的敏感字段。
 */

export type VocabularyItemType = 'word' | 'phrase'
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

/** 一条释义（词性 + 中文释义 + 用法）。 */
export interface StaticSense {
  partOfSpeech: PartOfSpeech | null
  meaningCn: string
  usageNote: string | null
}

/** 一条例句。 */
export interface StaticExample {
  englishText: string
  chineseText: string
  targetText: string
  targetStart: number
  targetEnd: number
}

/** 一条常见搭配（词组）。 */
export interface StaticCollocation {
  itemId: number
  text: string
  phraseType: string | null
  meaningCn: string
}

/** 静态词条（词 / 词组统一）。 */
export interface StaticVocabularyItem {
  id: number
  itemType: VocabularyItemType
  displayText: string
  phoneticBr: string | null
  phoneticUs: string | null
  difficulty: 'basic' | 'intermediate' | 'advanced'
  senses: StaticSense[]
  examples: StaticExample[]
  topics: VocabularyTopic[]
  examTypes: ('cet4' | 'cet6')[]
  /** 词条参与构成的词组 id 列表（用于单词 → 常见搭配反查）。 */
  collocationItemIds: number[]
  sortOrder: number
}

/** 静态数据根：打包进构建产物的全部词汇内容。 */
export interface StaticVocabularyData {
  version: number
  items: StaticVocabularyItem[]
}
