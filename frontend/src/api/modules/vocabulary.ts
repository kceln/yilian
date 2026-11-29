import { httpGet } from '@/api/request'
import type { PageData } from '@/types/api'
import type {
  VocabularyDetail,
  VocabularyListItem,
  VocabularyListQuery,
  VocabularyTaxonomy,
} from '@/types/vocabulary'

/** 词汇库内容接口（公开，不强制带 X-Client-Id）。 */
export const vocabularyApi = {
  /** 筛选字典：主题 / 级别 / 词性 / 类型 / 难度 */
  taxonomy: () => httpGet<VocabularyTaxonomy>('/vocabulary/taxonomy'),

  /** 词汇分页列表（只返回已审核、已发布的条目） */
  list: (query: VocabularyListQuery) =>
    httpGet<PageData<VocabularyListItem>>('/vocabulary', query),

  /** 词汇详情（带 X-Client-Id 时返回我的学习状态） */
  detail: (itemId: number) =>
    httpGet<VocabularyDetail>(`/vocabulary/${itemId}`),
}
