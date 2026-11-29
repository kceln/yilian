import { httpGet, httpPost, httpPut } from '@/api/request'
import type { PageData } from '@/types/api'
import type {
  PracticeResultOut,
  PracticeSelfRating,
  PracticeSessionListItem,
  PracticeSessionOut,
  PracticeSessionStartIn,
  PracticeStatsOut,
  PracticeSubmitOut,
} from '@/types/practiceSession'

/** 真题专项练习接口（需要 X-Client-Id，由 request 拦截器自动带上）。 */
export const practiceSessionApi = {
  /** 开始专项练习（组卷） */
  start: (payload: PracticeSessionStartIn) =>
    httpPost<PracticeSessionOut, PracticeSessionStartIn>(
      '/practice-sessions/sessions',
      payload,
    ),

  /** 会话详情（恢复） */
  session: (sessionId: number) =>
    httpGet<PracticeSessionOut>(`/practice-sessions/sessions/${sessionId}`),

  /** 保存草稿 */
  saveDraft: (sessionId: number, sessionItemId: number, translation: string) =>
    httpPut<PracticeSubmitOut, { session_item_id: number; translation: string }>(
      `/practice-sessions/sessions/${sessionId}/drafts`,
      { session_item_id: sessionItemId, translation },
    ),

  /** 提交一题（译文 + 自评） */
  submit: (
    sessionId: number,
    sessionItemId: number,
    translation: string | null,
    selfRating: PracticeSelfRating,
  ) =>
    httpPost<
      PracticeSubmitOut,
      { session_item_id: number; translation: string | null; self_rating: PracticeSelfRating }
    >(`/practice-sessions/sessions/${sessionId}/submit`, {
      session_item_id: sessionItemId,
      translation,
      self_rating: selfRating,
    }),

  /** 会话结果 */
  result: (sessionId: number) =>
    httpGet<PracticeResultOut>(`/practice-sessions/sessions/${sessionId}/result`),

  /** 历史记录 */
  history: (query: { page?: number; page_size?: number }) =>
    httpGet<PageData<PracticeSessionListItem>>('/practice-sessions/sessions', query),

  /** 统计（学习中心联动） */
  stats: () => httpGet<PracticeStatsOut>('/practice-sessions/stats'),
}
