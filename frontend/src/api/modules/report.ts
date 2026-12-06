import type { ApiResponse } from '@/types/api'
import type { ReportOut, StudyGoal } from '@/types/report'
import { buildReport, getGoals, updateGoals as updateGoalsLocal } from '@/services/local/reportService'

/**
 * 学习报告与学习目标接口（纯前端本地实现）。
 *
 * 线上版本不再依赖 FastAPI，报告与学习目标全部从 localStorage 的学习记录
 * 聚合而来。这里保留与原后端一致的签名与返回结构（ReportOut / StudyGoal），
 * 使视图层无需改动。
 */

function ok<T>(data: T): ApiResponse<T> {
  return { code: 200, message: 'success', data }
}

export const reportApi = {
  /** 综合学习报告（今日 / 7天 / 30天 / 累计） */
  overview: (range: string): Promise<ApiResponse<ReportOut>> =>
    Promise.resolve(ok(buildReport(range) as unknown as ReportOut)),

  /** 学习目标 */
  goals: (): Promise<ApiResponse<StudyGoal>> => {
    const g = getGoals()
    return Promise.resolve(
      ok({
        daily_new_words: g.dailyNewWords,
        daily_review_words: g.dailyReviewWords,
        daily_drill_questions: g.dailyDrillQuestions,
        daily_sentences: g.dailySentences,
      }),
    )
  },

  /** 更新学习目标 */
  updateGoals: (payload: Partial<StudyGoal>): Promise<ApiResponse<StudyGoal>> => {
    const g = updateGoalsLocal({
      dailyNewWords: payload.daily_new_words,
      dailyReviewWords: payload.daily_review_words,
      dailyDrillQuestions: payload.daily_drill_questions,
      dailySentences: payload.daily_sentences,
    })
    return Promise.resolve(
      ok({
        daily_new_words: g.dailyNewWords,
        daily_review_words: g.dailyReviewWords,
        daily_drill_questions: g.dailyDrillQuestions,
        daily_sentences: g.dailySentences,
      }),
    )
  },
}
