import type { ApiResponse, PageData } from '@/types/api'
import type {
  SentenceResultOut,
  SentenceSelfRating,
  SentenceSessionListItem,
  SentenceSessionOut,
  SentenceStartIn,
  SentenceStatsOut,
  SentenceSubmissionOut,
} from '@/types/sentence'
import {
  startSentenceSession,
  getSentenceSession,
  saveSentenceDraft,
  submitSentence,
  getSentenceResult,
  listSentenceSessions,
  sentenceStats,
} from '@/services/local/sentenceSessionService'

/**
 * 句子级翻译练习接口（纯前端本地实现，方案 B：弱化）。
 *
 * 线上版本不再依赖 FastAPI，会话与提交记录全部存 localStorage。
 * 保留与原后端一致的签名与返回结构，视图层无需改动。
 *
 * 注意：当前句子池为空（可公开的句子依赖已发布文章，而现有文章多为
 * 受版权保护的教材正文，不能自动公开），因此 `start` 会抛出
 * 「当前没有可练习的句子」。待获得授权句子数据后可无缝启用。
 */

function ok<T>(data: T): ApiResponse<T> {
  return { code: 200, message: 'success', data }
}

export const sentenceApi = {
  /** 开始句子练习（出题） */
  start: (payload: SentenceStartIn): Promise<ApiResponse<SentenceSessionOut>> => {
    try {
      const r = startSentenceSession(payload)
      return Promise.resolve(ok(r as unknown as SentenceSessionOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 会话详情（恢复） */
  session: (sessionId: number): Promise<ApiResponse<SentenceSessionOut>> => {
    try {
      const r = getSentenceSession(sessionId)
      return Promise.resolve(ok(r as unknown as SentenceSessionOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 保存草稿 */
  saveDraft: (
    sessionId: number,
    sessionItemId: number,
    translation: string,
  ): Promise<ApiResponse<SentenceSubmissionOut>> => {
    try {
      const r = saveSentenceDraft(sessionId, sessionItemId, translation)
      return Promise.resolve(ok(r as unknown as SentenceSubmissionOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 提交一句（译文 + 自评） */
  submit: (
    sessionId: number,
    sessionItemId: number,
    translation: string | null,
    selfRating: SentenceSelfRating,
  ): Promise<ApiResponse<SentenceSubmissionOut>> => {
    try {
      const r = submitSentence(sessionId, sessionItemId, translation, selfRating)
      return Promise.resolve(ok(r as unknown as SentenceSubmissionOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 会话结果 */
  result: (sessionId: number): Promise<ApiResponse<SentenceResultOut>> => {
    try {
      const r = getSentenceResult(sessionId)
      return Promise.resolve(ok(r as unknown as SentenceResultOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 历史记录 */
  history: (query: { page?: number; page_size?: number }): Promise<ApiResponse<PageData<SentenceSessionListItem>>> => {
    const page = query.page ?? 1
    const pageSize = query.page_size ?? 10
    const { items, total } = listSentenceSessions(page, pageSize)
    const data: PageData<SentenceSessionListItem> = {
      items: items as unknown as SentenceSessionListItem[],
      total,
      page,
      pages: Math.max(1, Math.ceil(total / pageSize)),
      page_size: pageSize,
    }
    return Promise.resolve(ok(data))
  },

  /** 统计（学习中心联动） */
  stats: (): Promise<ApiResponse<SentenceStatsOut>> => {
    try {
      const r = sentenceStats()
      return Promise.resolve(ok(r as unknown as SentenceStatsOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },
}
