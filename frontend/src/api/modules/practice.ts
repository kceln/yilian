import type { ApiResponse, PageData } from '@/types/api'
import { ApiError } from '@/api/apiError'
import type {
  AttemptDetail,
  AttemptListItem,
  AttemptListQuery,
  AttemptOut,
  PracticeOverview,
  PracticeTaxonomy,
  PrivateQuestionDetailPayload,
  PrivateQuestionListPayload,
  QuestionDetail,
  QuestionListItem,
  QuestionListQuery,
} from '@/types/practice'
import {
  buildPracticeOverview,
  getPracticeAttemptDetail,
  getPracticeQuestionDetail,
  getPracticeTaxonomy,
  getPrivateMaterial,
  listPracticeAttempts,
  listPracticeQuestions,
  listPrivateMaterials,
  saveAttemptDraft,
  startPracticeAttempt,
  submitPracticeAttempt,
  PracticeServiceError,
} from '@/services/local/practiceService'

/**
 * 题库与练习接口（纯前端本地实现）。
 *
 * 线上版本不再依赖 FastAPI，题库（12 道平台原创 mock 题）来自打包进产物的
 * 静态数据，练习记录存 localStorage。这里保留与原后端一致的签名与返回结构，
 * 使视图层无需改动。
 *
 * 参考译文是否下发由本地 resolveQuestionReference 统一裁决，前端只按
 * reference_available 决定是否渲染，不做任何「猜一下应该能看到」的判断。
 */

function ok<T>(data: T, message = 'success'): ApiResponse<T> {
  return { code: 200, message, data }
}

function notFound(message: string): ApiError {
  return new ApiError(message, 404)
}

export const practiceApi = {
  /** 题库首页统计（真实数据，无数据则为 0） */
  overview: (): Promise<ApiResponse<PracticeOverview>> =>
    Promise.resolve(ok(buildPracticeOverview() as unknown as PracticeOverview)),

  /** 筛选字典：考试类型 / 来源 / 主题 / 难度 / 年份 */
  taxonomy: (): Promise<ApiResponse<PracticeTaxonomy>> =>
    Promise.resolve(ok(getPracticeTaxonomy() as unknown as PracticeTaxonomy)),

  /** 题目分页列表 */
  list: (query: QuestionListQuery): Promise<ApiResponse<PageData<QuestionListItem>>> => {
    const page = query.page && query.page > 0 ? query.page : 1
    const pageSize = query.page_size && query.page_size > 0 ? query.page_size : 8
    const r = listPracticeQuestions(
      {
        keyword: query.keyword,
        exam_type: query.exam_type,
        source_type: query.source_type,
        exam_year: query.exam_year,
        topic: query.topic,
        difficulty: query.difficulty,
      },
      page,
      pageSize,
    )
    return Promise.resolve(
      ok({
        items: r.items as unknown as QuestionListItem[],
        total: r.total,
        page,
        page_size: pageSize,
        pages: r.pages,
      }),
    )
  },

  /** 题目详情（含我的草稿） */
  detail: (slug: string): Promise<ApiResponse<QuestionDetail>> => {
    const data = getPracticeQuestionDetail(slug)
    if (!data) return Promise.reject(notFound('题目不存在或尚未开放'))
    return Promise.resolve(ok(data as unknown as QuestionDetail))
  },

  /**
   * 私人材料列表。
   *
   * 私人材料（internal_only 真题）在纯前端版未导入，恒为空列表。
   */
  privateList: (): Promise<ApiResponse<PrivateQuestionListPayload>> =>
    Promise.resolve(ok(listPrivateMaterials() as unknown as PrivateQuestionListPayload)),

  /** 私人材料详情（纯前端版恒不存在） */
  privateDetail: (slug: string): Promise<ApiResponse<PrivateQuestionDetailPayload>> => {
    const data = getPrivateMaterial(slug)
    if (!data) return Promise.reject(notFound('题目不存在或尚未开放'))
    return Promise.resolve(ok(data as unknown as PrivateQuestionDetailPayload))
  },

  /** 开始练习：已有草稿时复用并提示 */
  startAttempt: (questionSlug: string, answerText = ''): Promise<ApiResponse<AttemptOut>> => {
    try {
      const { attempt, created } = startPracticeAttempt(questionSlug, answerText)
      return Promise.resolve(
        ok(
          attempt as unknown as AttemptOut,
          created ? '已开始练习' : '已恢复上次未提交的草稿',
        ),
      )
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 保存草稿 */
  saveDraft: (attemptId: number, answerText: string): Promise<ApiResponse<AttemptOut>> => {
    try {
      const saved = saveAttemptDraft(attemptId, answerText)
      return Promise.resolve(ok(saved as unknown as AttemptOut, '草稿已保存'))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 提交练习 */
  submit: (attemptId: number, answerText: string): Promise<ApiResponse<AttemptOut>> => {
    try {
      const submitted = submitPracticeAttempt(attemptId, answerText)
      return Promise.resolve(ok(submitted as unknown as AttemptOut, '已提交'))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 我的练习记录 */
  attempts: (query: AttemptListQuery): Promise<ApiResponse<PageData<AttemptListItem>>> => {
    const page = query.page && query.page > 0 ? query.page : 1
    const pageSize = query.page_size && query.page_size > 0 ? query.page_size : 10
    const r = listPracticeAttempts(query.status ?? null, page, pageSize)
    return Promise.resolve(
      ok({
        items: r.items as unknown as AttemptListItem[],
        total: r.total,
        page,
        page_size: pageSize,
        pages: r.pages,
      }),
    )
  },

  /** 单条练习记录 */
  attempt: (attemptId: number): Promise<ApiResponse<AttemptDetail>> => {
    const data = getPracticeAttemptDetail(attemptId)
    if (!data) return Promise.reject(notFound('练习记录不存在'))
    return Promise.resolve(ok(data as unknown as AttemptDetail))
  },
}

export { PracticeServiceError }
