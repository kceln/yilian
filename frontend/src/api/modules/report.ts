import { httpGet, httpPut } from '@/api/request'
import type { ReportOut, StudyGoal } from '@/types/report'

/** 学习报告与学习目标接口。 */
export const reportApi = {
  /** 综合学习报告 */
  overview: (range: string) =>
    httpGet<ReportOut>('/report/overview', { range }),

  /** 学习目标 */
  goals: () => httpGet<StudyGoal>('/report/goals'),

  /** 更新学习目标 */
  updateGoals: (payload: Partial<StudyGoal>) =>
    httpPut<StudyGoal, Partial<StudyGoal>>('/report/goals', payload),
}
