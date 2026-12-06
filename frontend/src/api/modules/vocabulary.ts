import type { ApiResponse, PageData } from '@/types/api'
import type {
  VocabularyDetail,
  VocabularyListItem,
  VocabularyListQuery,
  VocabularyTaxonomy,
  VocabularySense,
  VocabularyExample,
  MyVocabularyState,
} from '@/types/vocabulary'
import {
  allVocabularyItems,
  buildTaxonomy,
  getVocabularyItem,
  itemTypeLabel,
  examTypeLabel,
  difficultyLabel,
  posLabel,
  primaryMeaning,
  primaryPos,
  queryVocabulary,
  VOCABULARY_TOPIC_LABELS,
  type VocabularyTaxonomy as LocalTaxonomy,
} from '@/services/local/vocabularyData'
import type { StaticVocabularyItem, StaticSense, StaticExample } from '@/types/staticVocabulary'
import { getVocabState } from '@/services/local/studyStorage'
import type { VocabState } from '@/services/local/studyData'

/**
 * 词汇库内容接口（纯前端本地实现）。
 *
 * 线上版本不再依赖 FastAPI，改为直接读取打包进构建产物的静态词汇数据
 * （src/data/vocabulary.json）与 localStorage 中的学习状态。为最小化视图层改动，
 * 这里保留与原后端完全一致的导出签名与返回结构（ApiResponse<T> + snake_case 字段）。
 */

/** 成功响应的统一包装。 */
function ok<T>(data: T): ApiResponse<T> {
  return { code: 200, message: 'success', data }
}

/** 把静态释义映射为后端 snake_case 结构。 */
function mapSense(s: StaticSense): VocabularySense {
  return {
    part_of_speech: s.partOfSpeech,
    part_of_speech_label: posLabel(s.partOfSpeech),
    meaning_cn: s.meaningCn,
    usage_note: s.usageNote,
  }
}

/** 把静态例句映射为后端 snake_case 结构。 */
function mapExample(e: StaticExample): VocabularyExample {
  return {
    english_text: e.englishText,
    chinese_text: e.chineseText,
    target_text: e.targetText,
    target_start: e.targetStart,
    target_end: e.targetEnd,
  }
}

/** 我的学习状态 → 后端 snake_case。 */
function mapMyState(state: VocabState): MyVocabularyState {
  const statusLabel = STATUS_LABELS[state.status] ?? state.status
  const dueDate = state.dueAt ? state.dueAt.slice(0, 10) : null
  return {
    status: state.status,
    status_label: statusLabel,
    step: state.step,
    interval_days: state.intervalDays,
    due_date: dueDate,
    lapse_count: state.lapseCount,
    consecutive_correct: state.consecutiveCorrect,
  }
}

const STATUS_LABELS: Record<string, string> = {
  new: '新词',
  learning: '学习中',
  unfamiliar: '不熟悉',
  familiar: '基本掌握',
  mastered: '已掌握',
}

/** 把静态词条映射为后端列表项（snake_case）。 */
function mapListItem(item: StaticVocabularyItem): VocabularyListItem {
  return {
    id: item.id,
    item_type: item.itemType,
    item_type_label: itemTypeLabel(item.itemType),
    display_text: item.displayText,
    phonetic_br: item.phoneticBr,
    phonetic_us: item.phoneticUs,
    senses: item.senses.map(mapSense),
    difficulty: item.difficulty,
    difficulty_label: difficultyLabel(item.difficulty),
    topics: item.topics,
    topic_labels: item.topics.map((t) => VOCABULARY_TOPIC_LABELS[t]),
    exam_types: item.examTypes,
    exam_type_labels: item.examTypes.map(examTypeLabel),
    source_kinds: [],
    source_kind_labels: [],
    example_count: item.examples.length,
    collocation_count: item.collocationItemIds.length,
    exam_count: 0,
    primary_meaning: primaryMeaning(item),
  }
}

/** 把静态词条映射为后端详情（snake_case）。 */
function mapDetail(item: StaticVocabularyItem): VocabularyDetail {
  const collocations = item.collocationItemIds
    .map((cid) => getVocabularyItem(cid))
    .filter((c): c is StaticVocabularyItem => Boolean(c))
    .map((c) => ({
      item_id: c.id,
      text: c.displayText,
      phrase_type: null,
      phrase_type_label: null,
      meaning_cn: primaryMeaning(c),
    }))
  const state = getVocabState(item.id)
  return {
    ...mapListItem(item),
    examples: item.examples.map(mapExample),
    collocations,
    source_name: null,
    source_description: null,
    my_state: state ? mapMyState(state) : null,
  }
}

export const vocabularyApi = {
  /** 筛选字典：主题 / 级别 / 词性 / 类型 / 难度 */
  taxonomy: (): Promise<ApiResponse<VocabularyTaxonomy>> => {
    const local = buildTaxonomy()
    const mapped: VocabularyTaxonomy = {
      topics: local.topics,
      exam_types: local.examTypes.map((e) => ({
        code: e.code,
        label: e.label,
        count: e.count,
      })),
      parts_of_speech: local.partsOfSpeech.map((p) => ({
        code: p.code,
        label: p.label,
        count: p.count,
      })),
      item_types: local.itemTypes.map((t) => ({
        code: t.code,
        label: t.label,
        count: t.count,
      })),
      difficulties: local.difficulties.map((d) => ({
        code: d.code,
        label: d.label,
        count: d.count,
      })),
    }
    return Promise.resolve(ok(mapped))
  },

  /** 词汇分页列表（只返回已发布条目） */
  list: (query: VocabularyListQuery): Promise<ApiResponse<PageData<VocabularyListItem>>> => {
    const page = query.page && query.page > 0 ? query.page : 1
    const pageSize = query.page_size && query.page_size > 0 ? query.page_size : 12
    const result = queryVocabulary(
      {
        keyword: query.keyword,
        examType: query.exam_type,
        topic: query.topic,
        partOfSpeech: query.part_of_speech,
        itemType: query.item_type,
        difficulty: query.difficulty,
      },
      page,
      pageSize,
    )
    const data: PageData<VocabularyListItem> = {
      items: result.items.map(mapListItem),
      total: result.total,
      page,
      page_size: pageSize,
      pages: result.pages,
    }
    return Promise.resolve(ok(data))
  },

  /** 词汇详情（带我的学习状态） */
  detail: (itemId: number): Promise<ApiResponse<VocabularyDetail>> => {
    const item = getVocabularyItem(itemId)
    if (!item) {
      return Promise.reject(new Error('词汇不存在'))
    }
    return Promise.resolve(ok(mapDetail(item)))
  },
}

/** 供其它模块复用：全部词条 / 取词条 / 首释义 / 词性标签。 */
export { allVocabularyItems, getVocabularyItem, primaryMeaning, primaryPos, posLabel, examTypeLabel, itemTypeLabel, difficultyLabel }
export type { LocalTaxonomy }
