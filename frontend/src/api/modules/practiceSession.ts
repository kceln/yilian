import type { ApiResponse, PageData } from '@/types/api'
import type {
  PracticeResultOut,
  PracticeSelfRating,
  PracticeSessionListItem,
  PracticeSessionOut,
  PracticeSessionStartIn,
  PracticeStatsOut,
  PracticeSubmitOut,
} from '@/types/practiceSession'
import {
  startPracticeSession,
  getPracticeSession,
  savePracticeDraft,
  submitPractice,
  getPracticeResult,
  listPracticeSessions,
  practiceStats,
} from '@/services/local/practiceSessionService'

/**
 * 真题专项练习接口（纯前端本地实现）。
 *
 * 线上版本不再依赖 FastAPI，会话与提交记录全部存 localStorage。
 * 保留与原后端一致的签名与返回结构，视图层无需改动。
 *
 * 注意：33 道 internal_only 个人真题材料不进入静态数据（保持范围限制），
 * 因此 `source_type=past_exam` 组卷时题库为空，会抛出「当前没有可练习的题目」；
 * 平台原创模拟题（mock）可正常练习。
 */

function ok<T>(data: T): ApiResponse<T> {
  return { code: 200, message: 'success', data }
}

function fail(message: string): never {
  throw new Error(message)
}

export const practiceSessionApi = {
  /** 开始专项练习（组卷） */
  start: (payload: PracticeSessionStartIn): Promise<ApiResponse<PracticeSessionOut>> => {
    try {
      const r = startPracticeSession(payload)
      return Promise.resolve(ok(r as unknown as PracticeSessionOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 会话详情（恢复） */
  session: (sessionId: number): Promise<ApiResponse<PracticeSessionOut>> => {
    try {
      const r = getPracticeSession(sessionId)
      return Promise.resolve(ok(r as unknown as PracticeSessionOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 保存草稿 */
  saveDraft: (
    sessionId: number,
    sessionItemId: number,
    translation: string,
  ): Promise<ApiResponse<PracticeSubmitOut>> => {
    try {
      const r = savePracticeDraft(sessionId, sessionItemId, translation)
      return Promise.resolve(ok(r as unknown as PracticeSubmitOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 提交一题（译文 + 自评） */
  submit: (
    sessionId: number,
    sessionItemId: number,
    translation: string | null,
    selfRating: PracticeSelfRating,
  ): Promise<ApiResponse<PracticeSubmitOut>> => {
    try {
      const r = submitPractice(sessionId, sessionItemId, translation, selfRating)
      return Promise.resolve(ok(r as unknown as PracticeSubmitOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 会话结果 */
  result: (sessionId: number): Promise<ApiResponse<PracticeResultOut>> => {
    try {
      const r = getPracticeResult(sessionId)
      return Promise.resolve(ok(r as unknown as PracticeResultOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },

  /** 历史记录 */
  history: (query: { page?: number; page_size?: number }): Promise<ApiResponse<PageData<PracticeSessionListItem>>> => {
    const page = query.page ?? 1
    const pageSize = query.page_size ?? 10
    const { items, total } = listPracticeSessions(page, pageSize)
    const data: PageData<PracticeSessionListItem> = {
      items: items as unknown as PracticeSessionListItem[],
      total,
      page,
      pages: Math.max(1, Math.ceil(total / pageSize)),
      page_size: pageSize,
    }
    return Promise.resolve(ok(data))
  },

  /** 统计（学习中心联动） */
  stats: (): Promise<ApiResponse<PracticeStatsOut>> => {
    try {
      const r = practiceStats()
      return Promise.resolve(ok(r as unknown as PracticeStatsOut))
    } catch (error) {
      return Promise.reject(error instanceof Error ? error : new Error(String(error)))
    }
  },
}

export { fail }
