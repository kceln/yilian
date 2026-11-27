import { httpGet } from '@/api/request'
import type { PageData } from '@/types/api'
import type {
  ArticleDetail,
  ArticleListItem,
  ArticleListQuery,
  ArticleTaxonomy,
} from '@/types/article'

/**
 * 学习中心接口。
 * 组件不直接拼 URL，统一在这里维护，便于后续替换或增加缓存策略。
 */
export const articleApi = {
  /** 文章分页列表，支持关键词 / 分类 / 难度组合筛选 */
  list: (query: ArticleListQuery) =>
    httpGet<PageData<ArticleListItem>>('/articles', query),

  /** 文章详情：双语逐句 + 重点标注 */
  detail: (slug: string) =>
    httpGet<ArticleDetail>(`/articles/${encodeURIComponent(slug)}`),

  /** 分类与难度字典（中文名由后端统一提供） */
  taxonomy: () => httpGet<ArticleTaxonomy>('/articles/taxonomy'),
}
