import type { ApiResponse, PageData } from '@/types/api'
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
import {
  startReciteSession,
  submitReciteAnswer,
  abandonReciteSession,
  StudyStateError,
} from '@/services/local/studySessionService'
import {
  buildOverview,
  buildWrongBookStats,
  listWeakness,
  listWrongBook,
  listBucket,
} from '@/services/local/studyStatsService'
import { loadStudyData, mutateStudyData } from '@/services/local/studyStore'
import { getVocabularyItem, primaryMeaning } from '@/services/local/vocabularyData'

/**
 * 学习与复习接口（纯前端本地实现）。
 *
 * 线上版本不再依赖 FastAPI，学习状态（词汇状态、复习日志、背诵会话、错词本、
 * 薄弱词汇）全部存 localStorage。这里保留与原后端一致的签名与返回结构，
 * 使视图层无需改动。
 */

function ok<T>(data: T): ApiResponse<T> {
  return { code: 200, message: 'success', data }
}

/** 把本地会话进度映射为后端 SessionStartOut。 */
function toSessionStartOut(
  r: ReturnType<typeof startReciteSession>,
): SessionStartOut {
  return {
    session: {
      id: r.session.id,
      kind: r.session.kind,
      status: r.session.status,
      total: r.session.total,
      answered: r.session.answered,
      correct: r.session.correct,
    },
    current: r.current,
    today_new_learned: r.today_new_learned,
    today_new_target: r.today_new_target,
    remaining: r.remaining,
    resumed: r.resumed,
  }
}

export const studyApi = {
  /** 学习中心首页统计 */
  overview: (): Promise<ApiResponse<StudyOverview>> =>
    Promise.resolve(ok(buildOverview())),

  /** 我的学习设置 */
  settings: (): Promise<ApiResponse<StudySettings>> => {
    const s = loadStudyData().settings
    return Promise.resolve(
      ok({
        target_exam_type: s.targetExamType,
        daily_new_limit: s.dailyNewLimit,
        daily_review_limit: s.dailyReviewLimit,
      }),
    )
  },

  /** 更新学习设置 */
  updateSettings: (payload: Partial<StudySettings>): Promise<ApiResponse<StudySettings>> => {
    const data = loadStudyData()
    if (payload.target_exam_type) data.settings.targetExamType = payload.target_exam_type as 'cet4' | 'cet6'
    if (typeof payload.daily_new_limit === 'number') data.settings.dailyNewLimit = payload.daily_new_limit
    if (typeof payload.daily_review_limit === 'number') data.settings.dailyReviewLimit = payload.daily_review_limit
    mutateStudyData(() => {})
    const s = data.settings
    return Promise.resolve(
      ok({
        target_exam_type: s.targetExamType,
        daily_new_limit: s.dailyNewLimit,
        daily_review_limit: s.dailyReviewLimit,
      }),
    )
  },

  /** 开始或恢复背诵会话 */
  startSession: (payload: SessionStartIn): Promise<ApiResponse<SessionStartOut>> => {
    try {
      const r = startReciteSession(payload.scope, payload.count ?? 20)
      return Promise.resolve(ok(toSessionStartOut(r)))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 会话详情（恢复） */
  session: (sessionId: number): Promise<ApiResponse<SessionStartOut>> => {
    const data = loadStudyData()
    const session = data.studySessions.find((s) => s.id === sessionId)
    if (!session) return Promise.reject(new Error('会话不存在'))
    // 复用恢复逻辑（找到进行中的 recite 会话）
    const r = startReciteSession(undefined, 0)
    return Promise.resolve(ok(toSessionStartOut(r)))
  },

  /** 提交一题评分 */
  answer: (sessionId: number, payload: AnswerIn): Promise<ApiResponse<AnswerOut>> => {
    try {
      const r = submitReciteAnswer(
        sessionId,
        payload.session_item_id,
        payload.client_event_id,
        payload.rating,
        payload.response_ms,
      )
      return Promise.resolve(ok(r as unknown as AnswerOut))
    } catch (error) {
      return Promise.reject(error)
    }
  },

  /** 放弃会话 */
  abandon: (sessionId: number): Promise<ApiResponse<null>> => {
    abandonReciteSession(sessionId)
    return Promise.resolve(ok(null))
  },

  /** 历史会话 */
  sessions: (query: { page?: number; page_size?: number } = {}): Promise<ApiResponse<PageData<SessionListItem>>> => {
    const data = loadStudyData()
    const page = query.page && query.page > 0 ? query.page : 1
    const pageSize = query.page_size && query.page_size > 0 ? query.page_size : 20
    const sessions = [...data.studySessions]
      .filter((s) => s.kind === 'recite')
      .sort((a, b) => b.id - a.id)

    const total = sessions.length
    const pages = Math.max(1, Math.ceil(total / pageSize))
    const start = (page - 1) * pageSize
    const items: SessionListItem[] = sessions.slice(start, start + pageSize).map((s) => {
      const answered = s.items.filter((i) => i.status === 'answered').length
      const correct = s.items.filter(
        (i) => i.status === 'answered' && (i.payload as { correct?: boolean }).correct === true,
      ).length
      return {
        id: s.id,
        kind: s.kind,
        status: s.status,
        study_date: s.studyDate,
        total: s.items.length,
        answered,
        correct,
        finished_at: s.finishedAt,
        created_at: s.createdAt,
      }
    })

    return Promise.resolve(
      ok({ items, total, page, page_size: pageSize, pages }),
    )
  },

  /** 错词本 */
  wrongBook: (): Promise<ApiResponse<WrongBookItem[]>> =>
    Promise.resolve(ok(listWrongBook() as WrongBookItem[])),

  /** 错词强化中心（统计 + 筛选排序搜索） */
  wrongBookCenter: (query: {
    topic?: string
    exam_type?: string
    item_type?: string
    sort?: string
    keyword?: string
  }): Promise<ApiResponse<WrongBookCenter>> => {
    const stats = buildWrongBookStats()
    let items = listWrongBook().map((it) => {
      const item = getVocabularyItem(it.item_id)
      return {
        ...it,
        meaning: item ? primaryMeaning(item) : '',
        topics: item ? item.topics : [],
        exam_types: item ? item.examTypes : [],
        due_date: it.due_at ? it.due_at.slice(0, 10) : null,
      }
    })

    if (query.topic) items = items.filter((i) => i.topics.includes(query.topic as never))
    if (query.exam_type) items = items.filter((i) => i.exam_types.includes(query.exam_type as never))
    if (query.item_type) items = items.filter((i) => i.item_type === query.item_type)
    if (query.keyword) {
      const kw = query.keyword.toLowerCase()
      items = items.filter((i) => i.display_text.toLowerCase().includes(kw))
    }

    if (query.sort === 'count') {
      items.sort((a, b) => b.wrong_count - a.wrong_count || a.item_id - b.item_id)
    } else {
      items.sort((a, b) => (b.last_wrong_at ?? '').localeCompare(a.last_wrong_at ?? ''))
    }

    return Promise.resolve(
      ok({
        stats,
        items: items as unknown as WrongBookCenter['items'],
        total: items.length,
      }),
    )
  },

  /** 薄弱词汇列表 */
  weakness: (): Promise<ApiResponse<WeaknessItem[]>> =>
    Promise.resolve(ok(listWeakness() as WeaknessItem[])),

  /** 待复习列表 */
  due: (): Promise<ApiResponse<VocabularyListBucket[]>> =>
    Promise.resolve(ok(listBucket(null, true) as VocabularyListBucket[])),

  /** 已掌握列表 */
  mastered: (): Promise<ApiResponse<VocabularyListBucket[]>> =>
    Promise.resolve(ok(listBucket(['mastered']) as VocabularyListBucket[])),

  /** 模糊词汇列表 */
  fuzzy: (): Promise<ApiResponse<VocabularyListBucket[]>> =>
    Promise.resolve(ok(listBucket(['unfamiliar']) as VocabularyListBucket[])),
}

export { StudyStateError }
