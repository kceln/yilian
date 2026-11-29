import { httpGet, httpPost, httpPut } from '@/api/request'
import type { PageData } from '@/types/api'
import type {
  SentenceResultOut,
  SentenceSelfRating,
  SentenceSessionListItem,
  SentenceSessionOut,
  SentenceStartIn,
  SentenceStatsOut,
  SentenceSubmissionOut,
} from '@/types/sentence'

/** 句子级翻译练习接口（需要 X-Client-Id，由 request 拦截器自动带上）。 */
export const sentenceApi = {
  /** 开始句子练习（出题） */
  start: (payload: SentenceStartIn) =>
    httpPost<SentenceSessionOut, SentenceStartIn>('/sentence-practice/sessions', payload),

  /** 会话详情（恢复） */
  session: (sessionId: number) =>
    httpGet<SentenceSessionOut>(`/sentence-practice/sessions/${sessionId}`),

  /** 保存草稿 */
  saveDraft: (sessionId: number, sessionItemId: number, translation: string) =>
    httpPut<SentenceSubmissionOut, { session_item_id: number; translation: string }>(
      `/sentence-practice/sessions/${sessionId}/drafts`,
      { session_item_id: sessionItemId, translation },
    ),

  /** 提交一句（译文 + 自评） */
  submit: (sessionId: number, sessionItemId: number, translation: string | null, selfRating: SentenceSelfRating) =>
    httpPost<
      SentenceSubmissionOut,
      { session_item_id: number; translation: string | null; self_rating: SentenceSelfRating }
    >(`/sentence-practice/sessions/${sessionId}/submit`, {
      session_item_id: sessionItemId,
      translation,
      self_rating: selfRating,
    }),

  /** 会话结果 */
  result: (sessionId: number) =>
    httpGet<SentenceResultOut>(`/sentence-practice/sessions/${sessionId}/result`),

  /** 历史记录 */
  history: (query: { page?: number; page_size?: number }) =>
    httpGet<PageData<SentenceSessionListItem>>('/sentence-practice/sessions', query),

  /** 统计（学习中心联动） */
  stats: () => httpGet<SentenceStatsOut>('/sentence-practice/stats'),
}
