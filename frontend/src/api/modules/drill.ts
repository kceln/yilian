import { httpGet, httpPost } from '@/api/request'
import type { PageData } from '@/types/api'
import type {
  DrillAnswerIn,
  DrillAnswerOut,
  DrillHistoryItem,
  DrillResult,
  DrillSessionOut,
  DrillStartIn,
  DrillStartOut,
} from '@/types/drill'

/** 词汇专项练习接口（需要 X-Client-Id，由 request 拦截器自动带上）。 */
export const drillApi = {
  /** 创建专项练习（出题） */
  start: (payload: DrillStartIn) =>
    httpPost<DrillStartOut, DrillStartIn>('/drill/sessions', payload),

  /** 练习会话（含已答状态） */
  session: (sessionId: number) =>
    httpGet<DrillSessionOut>(`/drill/sessions/${sessionId}`),

  /** 提交一题答案 */
  answer: (sessionId: number, payload: DrillAnswerIn) =>
    httpPost<DrillAnswerOut, DrillAnswerIn>(
      `/drill/sessions/${sessionId}/answers`,
      payload,
    ),

  /** 练习结果 */
  result: (sessionId: number) =>
    httpGet<DrillResult>(`/drill/sessions/${sessionId}/result`),

  /** 本次练习答错的词条 id（用于精确重练） */
  wrongItemIds: (sessionId: number) =>
    httpGet<{ item_ids: number[] }>(`/drill/sessions/${sessionId}/wrong-item-ids`),

  /** 历史练习记录 */
  history: (query: { page?: number; page_size?: number }) =>
    httpGet<PageData<DrillHistoryItem>>('/drill/sessions', query),
}
