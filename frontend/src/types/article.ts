/** 学习中心数据结构，与后端 app/schemas/article.py 保持一致 */

/** 文章分类 */
export type ArticleCategory =
  | 'traditional_culture'
  | 'chinese_history'
  | 'social_development'
  | 'technology_innovation'
  | 'education_culture'
  | 'ecology_environment'

/** 难度等级 */
export type ArticleLevel = 'cet4_basic' | 'cet4_advanced' | 'cet6_advanced'

/** 内容来源类型：原创练习素材 / 历年真题 / 教材配套素材 */
export type ContentSourceType = 'original' | 'past_exam' | 'textbook'

/** 重点标注类型 */
export type AnnotationType = 'vocabulary' | 'phrase' | 'sentence_pattern'

/** 标注偏离的文本语言 */
export type TextLanguage = 'en' | 'zh'

/** 筛选项 */
export interface TaxonomyOption {
  code: string
  label: string
}

/** GET /api/v1/articles/taxonomy */
export interface ArticleTaxonomy {
  categories: TaxonomyOption[]
  levels: TaxonomyOption[]
}

/** 列表页单条文章 */
export interface ArticleListItem {
  id: number
  slug: string
  title: string
  subtitle: string | null
  summary: string
  category: ArticleCategory
  level: ArticleLevel
  estimated_minutes: number
  source_type: ContentSourceType
  source_label: string
  exam_type: string | null
  exam_year: number | null
  created_at: string
  category_label: string
  level_label: string
  source_type_label: string
}

/** 句子中的一条重点标注（位置为 Unicode 码点偏移，左闭右开） */
export interface ArticleAnnotation {
  id: number
  annotation_type: AnnotationType
  annotation_type_label: string
  english_start: number
  english_end: number
  chinese_start: number
  chinese_end: number
  english_text: string
  chinese_text: string
  part_of_speech: string | null
  meaning: string
  explanation: string | null
  example_en: string | null
  example_zh: string | null
  sort_order: number
}

/** 一组中英文对应句子 */
export interface ArticleSentence {
  id: number
  paragraph_index: number
  sentence_index: number
  chinese_text: string
  english_text: string
  explanation: string | null
  sort_order: number
  annotations: ArticleAnnotation[]
}

/** 标注统计 */
export interface AnnotationStats {
  vocabulary: number
  phrase: number
  sentence_pattern: number
  total: number
}

/** 文章体量统计 */
export interface ArticleStats {
  paragraph_count: number
  sentence_count: number
  annotations: AnnotationStats
}

/** GET /api/v1/articles/{slug} */
export interface ArticleDetail extends ArticleListItem {
  status: string
  sentences: ArticleSentence[]
  stats: ArticleStats
}

/** 列表查询参数 */
export interface ArticleListQuery {
  keyword?: string
  category?: string
  level?: string
  page?: number
  page_size?: number
}
