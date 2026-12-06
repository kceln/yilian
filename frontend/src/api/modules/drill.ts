import type { ApiResponse, PageData } from '@/types/api'
import type {
  DrillAnswerIn,
  DrillAnswerOut,
  DrillHistoryItem,
  DrillResult,
  DrillSessionOut,
  DrillStartIn,
  DrillStartOut,
} from '@/types/drill'
import {
  startDrill,
  getDrillSession,
  submitDrillAnswer,
  getDrillResult,
  getDrillWrongItemIds,
  listDrillHistory,
  DrillStateError,
} from '@/services/local/drillService'

/**
 * 词汇专项练习接口（纯前端本地实现）。
 *
 * 线上版本不再依赖 FastAPI，练习会话、判分、结果全部存 localStorage。
 * 这里保留与原后端一致的签名与返回结构，使视图层无需改动。
 */

function ok<T>(data: T): ApiResponse<T> {
  return { code: 200, message: 'success', data }
}

export const drillApi = {
  /** 创建专项练习（出题） */
  start: (payload: DrillStartIn): Promise<ApiResponse<DrillStartOut>> => {
    try {
      const r = startDrill({
        mode: payload.mode,
        scope: payload.scope,
        special: payload.special ?? null,
        only_type: payload.only_type ?? null,
        count: payload.count,
        seed: payload.seed,
        item_ids: payload.item_ids,
      })
      return Promise.resolve(ok(r))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 练习会话（含已答状态） */
  session: (sessionId: number): Promise<ApiResponse<DrillSessionOut>> => {
    try {
      return Promise.resolve(ok(getDrillSession(sessionId)))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 提交一题答案 */
  answer: (sessionId: number, payload: DrillAnswerIn): Promise<ApiResponse<DrillAnswerOut>> => {
    try {
      const r = submitDrillAnswer(
        sessionId,
        payload.session_item_id,
        payload.client_event_id,
        payload.chosen,
        payload.response_ms,
      )
      return Promise.resolve(ok(r))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 练习结果 */
  result: (sessionId: number): Promise<ApiResponse<DrillResult>> => {
    try {
      return Promise.resolve(ok(getDrillResult(sessionId) as DrillResult))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 本次练习答错的词条 id（用于精确重练） */
  wrongItemIds: (sessionId: number): Promise<ApiResponse<{ item_ids: number[] }>> => {
    try {
      return Promise.resolve(ok({ item_ids: getDrillWrongItemIds(sessionId) }))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 历史练习记录 */
  history: (query: { page?: number; page_size?: number } = {}): Promise<ApiResponse<PageData<DrillHistoryItem>>> => {
    try {
      const page = query.page && query.page > 0 ? query.page : 1
      const pageSize = query.page_size && query.page_size > 0 ? query.page_size : 20
      const { items, total } = listDrillHistory(page, pageSize)
      const pages = Math.max(1, Math.ceil(total / pageSize))
      return Promise.resolve(
        ok({ items: items as DrillHistoryItem[], total, page, page_size: pageSize, pages }),
      )
    } catch (error) {
      return Promise.reject(error)
    }
  },
}

export { DrillStateError }
