/**
 * 静态词汇内容的加载与查询（打包进构建产物，不写 localStorage）。
 *
 * 从 src/data/vocabulary.json 读取 451 条已发布词汇，提供与后端
 * vocabulary_service 对齐的查询能力：taxonomy / list（筛选分页）/ detail。
 */

import rawVocabulary from '@/data/vocabulary.json'
import type {
  StaticVocabularyData,
  StaticVocabularyItem,
  VocabularyTopic,
} from '@/types/staticVocabulary'

const data = rawVocabulary as StaticVocabularyData

/** 词汇主题标签（与后端 core/taxonomy.py 对齐）。 */
export const VOCABULARY_TOPIC_LABELS: Record<VocabularyTopic, string> = {
  traditional_culture: '中国传统文化',
  traditional_festivals: '传统节日',
  food_culture: '饮食文化',
  architecture: '建筑文化',
  history: '历史与文化遗产',
  education: '教育',
  science_technology: '科技',
  economy: '经济',
  ecology_environment: '生态环境',
  social_life: '社会生活',
}

export const VOCABULARY_TOPIC_ORDER: VocabularyTopic[] = [
  'traditional_culture',
  'traditional_festivals',
  'food_culture',
  'architecture',
  'history',
  'education',
  'science_technology',
  'economy',
  'ecology_environment',
  'social_life',
]

const EXAM_TYPE_LABELS: Record<string, string> = {
  cet4: '四级',
  cet6: '六级',
}

const ITEM_TYPE_LABELS: Record<string, string> = {
  word: '单词',
  phrase: '词组',
}

const POS_LABELS: Record<string, string> = {
  n: '名词',
  v: '动词',
  adj: '形容词',
  adv: '副词',
  prep: '介词',
  conj: '连词',
  pron: '代词',
  num: '数词',
  art: '冠词',
  interj: '感叹词',
  aux: '助动词',
}

const DIFFICULTY_LABELS: Record<string, string> = {
  basic: '基础',
  intermediate: '中级',
  advanced: '高级',
}

/** 取全部静态词条。 */
export function allVocabularyItems(): StaticVocabularyItem[] {
  return data.items
}

/** 取词条列表（按稳定顺序）。 */
export function vocabularyItems(): StaticVocabularyItem[] {
  return [...data.items].sort(
    (a, b) =>
      (a.itemType === b.itemType ? 0 : a.itemType === 'word' ? -1 : 1) ||
      a.sortOrder - b.sortOrder ||
      a.id - b.id,
  )
}

/** 按 id 查词条。 */
export function getVocabularyItem(id: number): StaticVocabularyItem | undefined {
  return data.items.find((i) => i.id === id)
}

/** 词条的首条中文释义（用于列表卡片）。 */
export function primaryMeaning(item: StaticVocabularyItem): string {
  return item.senses[0]?.meaningCn ?? ''
}

/** 词条的首条词性。 */
export function primaryPos(item: StaticVocabularyItem): string | null {
  return item.senses[0]?.partOfSpeech ?? null
}

/** 词性标签。 */
export function posLabel(pos: string | null): string | null {
  if (!pos) return null
  return POS_LABELS[pos] ?? pos
}

/** 考试级别标签。 */
export function examTypeLabel(code: string): string {
  return EXAM_TYPE_LABELS[code] ?? code
}

/** 类型标签。 */
export function itemTypeLabel(code: string): string {
  return ITEM_TYPE_LABELS[code] ?? code
}

/** 难度标签。 */
export function difficultyLabel(code: string): string {
  return DIFFICULTY_LABELS[code] ?? code
}

export interface VocabularyTaxonomy {
  topics: { code: string; label: string; count: number }[]
  examTypes: { code: string; label: string; count: number }[]
  partsOfSpeech: { code: string; label: string; count: number }[]
  itemTypes: { code: string; label: string; count: number }[]
  difficulties: { code: string; label: string; count: number }[]
}

/** 构建筛选字典（与后端 /vocabulary/taxonomy 对齐）。 */
export function buildTaxonomy(): VocabularyTaxonomy {
  const items = vocabularyItems()

  const topicCount: Record<string, number> = {}
  const examCount: Record<string, number> = {}
  const posCount: Record<string, number> = {}
  const itemTypeCount: Record<string, number> = {}
  const difficultyCount: Record<string, number> = {}

  for (const item of items) {
    for (const t of item.topics) topicCount[t] = (topicCount[t] ?? 0) + 1
    for (const e of item.examTypes) examCount[e] = (examCount[e] ?? 0) + 1
    const pos = primaryPos(item)
    if (pos) posCount[pos] = (posCount[pos] ?? 0) + 1
    itemTypeCount[item.itemType] = (itemTypeCount[item.itemType] ?? 0) + 1
    difficultyCount[item.difficulty] = (difficultyCount[item.difficulty] ?? 0) + 1
  }

  return {
    topics: VOCABULARY_TOPIC_ORDER.map((t) => ({
      code: t,
      label: VOCABULARY_TOPIC_LABELS[t],
      count: topicCount[t] ?? 0,
    })),
    examTypes: Object.entries(examCount)
      .map(([code, count]) => ({ code, label: examTypeLabel(code), count }))
      .sort((a, b) => a.code.localeCompare(b.code)),
    partsOfSpeech: Object.entries(posCount)
      .map(([code, count]) => ({ code, label: posLabel(code) ?? code, count }))
      .sort((a, b) => a.code.localeCompare(b.code)),
    itemTypes: Object.entries(itemTypeCount)
      .map(([code, count]) => ({ code, label: itemTypeLabel(code), count }))
      .sort((a, b) => a.code.localeCompare(b.code)),
    difficulties: Object.entries(difficultyCount)
      .map(([code, count]) => ({ code, label: difficultyLabel(code), count }))
      .sort((a, b) => a.code.localeCompare(b.code)),
  }
}

export interface VocabularyFilter {
  keyword?: string
  examType?: string
  topic?: string
  partOfSpeech?: string
  itemType?: string
  difficulty?: string
}

/** 按筛选条件过滤词条。 */
export function filterVocabulary(filters: VocabularyFilter): StaticVocabularyItem[] {
  let result = vocabularyItems()

  if (filters.examType) {
    const examType = filters.examType
    result = result.filter((i) => i.examTypes.includes(examType as 'cet4' | 'cet6'))
  }
  if (filters.topic) {
    result = result.filter((i) => i.topics.includes(filters.topic as VocabularyTopic))
  }
  if (filters.partOfSpeech) {
    result = result.filter((i) => primaryPos(i) === filters.partOfSpeech)
  }
  if (filters.itemType) {
    result = result.filter((i) => i.itemType === filters.itemType)
  }
  if (filters.difficulty) {
    result = result.filter((i) => i.difficulty === filters.difficulty)
  }
  if (filters.keyword) {
    const kw = filters.keyword.trim().toLowerCase()
    if (kw) {
      result = result.filter((i) => i.displayText.toLowerCase().includes(kw))
    }
  }
  return result
}

/** 分页查询（与后端 list 对齐）。 */
export function queryVocabulary(
  filters: VocabularyFilter,
  page: number,
  pageSize: number,
): { items: StaticVocabularyItem[]; total: number; pages: number } {
  const filtered = filterVocabulary(filters)
  const total = filtered.length
  const pages = Math.max(1, Math.ceil(total / pageSize))
  const start = (page - 1) * pageSize
  const items = filtered.slice(start, start + pageSize)
  return { items, total, pages }
}
