import { httpGet, httpPost, httpPut } from '@/api/request'
import type { PageData } from '@/types/api'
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

/**
 * 题库与练习接口。
 * 参考译文是否下发由后端裁决，前端只按 reference_available 决定是否渲染，
 * 不在前端做任何「猜一下应该能看到」的判断。
 */
export const practiceApi = {
  /** 题库首页统计（真实数据，无数据则为 0） */
  overview: () => httpGet<PracticeOverview>('/practice/overview'),

  /** 筛选字典：考试类型 / 来源 / 主题 / 难度 / 年份 */
  taxonomy: () => httpGet<PracticeTaxonomy>('/practice/questions/taxonomy'),

  /** 题目分页列表 */
  list: (query: QuestionListQuery) =>
    httpGet<PageData<QuestionListItem>>('/practice/questions', query),

  /** 题目详情（含我的草稿） */
  detail: (slug: string) =>
    httpGet<QuestionDetail>(`/practice/questions/${encodeURIComponent(slug)}`),

  /**
   * 私人材料列表。
   *
   * 与公开列表是两条独立接口：私人材料未核验、未发布，永远不会出现在
   * `/practice/questions` 里。走同一个接口用参数区分的话，一旦某个调用方
   * 传错参数，隔离就失效了。
   */
  privateList: () =>
    httpGet<PrivateQuestionListPayload>('/practice/private/questions'),

  /** 私人材料详情（同样带草稿，参考译文是否下发由后端决定） */
  privateDetail: (slug: string) =>
    httpGet<PrivateQuestionDetailPayload>(
      `/practice/private/questions/${encodeURIComponent(slug)}`,
    ),

  /** 开始练习：已有草稿时后端会复用并提示 */
  startAttempt: (questionSlug: string, answerText = '') =>
    httpPost<AttemptOut, { question_slug: string; answer_text: string }>(
      '/practice/attempts',
      { question_slug: questionSlug, answer_text: answerText },
    ),

  /** 保存草稿 */
  saveDraft: (attemptId: number, answerText: string) =>
    httpPut<AttemptOut, { answer_text: string }>(
      `/practice/attempts/${attemptId}`,
      { answer_text: answerText },
    ),

  /** 提交练习 */
  submit: (attemptId: number, answerText: string) =>
    httpPost<AttemptOut, { answer_text: string }>(
      `/practice/attempts/${attemptId}/submit`,
      { answer_text: answerText },
    ),

  /** 我的练习记录 */
  attempts: (query: AttemptListQuery) =>
    httpGet<PageData<AttemptListItem>>('/practice/attempts', query),

  /** 单条练习记录 */
  attempt: (attemptId: number) =>
    httpGet<AttemptDetail>(`/practice/attempts/${attemptId}`),
}
