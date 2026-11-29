import { httpGet, httpPost, httpPut } from '@/api/request'
import type { PageData } from '@/types/api'
import type {
  AnswerIn,
  AnswerOut,
  SessionListItem,
  SessionStartIn,
  SessionStartOut,
  StudyOverview,
  StudySettings,
  VocabularyListBucket,
  WeaknessItem,
  WrongBookCenter,
  WrongBookItem,
} from '@/types/study'

/** 学习与复习接口（需要 X-Client-Id，由 request 拦截器自动带上）。 */
export const studyApi = {
  /** 学习中心首页统计 */
  overview: () => httpGet<StudyOverview>('/study/overview'),

  /** 我的学习设置 */
  settings: () => httpGet<StudySettings>('/study/settings'),

  /** 更新学习设置 */
  updateSettings: (payload: Partial<StudySettings>) =>
    httpPut<StudySettings, Partial<StudySettings>>('/study/settings', payload),

  /** 开始或恢复背诵会话 */
  startSession: (payload: SessionStartIn) =>
    httpPost<SessionStartOut, SessionStartIn>('/study/sessions', payload),

  /** 会话详情（恢复） */
  session: (sessionId: number) =>
    httpGet<SessionStartOut>(`/study/sessions/${sessionId}`),

  /** 提交一题评分 */
  answer: (sessionId: number, payload: AnswerIn) =>
    httpPost<AnswerOut, AnswerIn>(`/study/sessions/${sessionId}/answers`, payload),

  /** 放弃会话 */
  abandon: (sessionId: number) =>
    httpPost<null>(`/study/sessions/${sessionId}/abandon`),

  /** 历史会话 */
  sessions: (query: { page?: number; page_size?: number }) =>
    httpGet<PageData<SessionListItem>>('/study/sessions', query),

  /** 错词本 */
  wrongBook: () => httpGet<WrongBookItem[]>('/study/wrong-book'),

  /** 错词强化中心（统计 + 筛选排序搜索） */
  wrongBookCenter: (query: {
    topic?: string
    exam_type?: string
    item_type?: string
    sort?: string
    keyword?: string
  }) => httpGet<WrongBookCenter>('/study/wrong-book/center', query),

  /** 薄弱词汇列表 */
  weakness: () => httpGet<WeaknessItem[]>('/study/weakness'),

  /** 待复习列表 */
  due: () => httpGet<VocabularyListBucket[]>('/study/due'),

  /** 已掌握列表 */
  mastered: () => httpGet<VocabularyListBucket[]>('/study/mastered'),

  /** 模糊词汇列表 */
  fuzzy: () => httpGet<VocabularyListBucket[]>('/study/fuzzy'),
}
