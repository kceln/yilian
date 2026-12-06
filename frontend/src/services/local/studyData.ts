/**
 * 本地学习数据的核心数据结构（纯前端版的数据模型中枢）。
 *
 * 与后端 app/models/study.py、practice_session.py、sentence.py 的语义对齐，
 * 但全部改为可 JSON 序列化的 plain object，存进 localStorage。
 *
 * 关键不变量：
 * 1. 复习日志只追加、幂等去重（client_event_id 唯一）。
 * 2. 状态行是日志的计算结果，由复习算法（services/local/reviewAlgorithm.ts）增量维护。
 * 3. 掌握状态（new/learning/unfamiliar/familiar/mastered）与复习档位（step 0–5）是两个独立概念。
 */

export type MasteryStatus = 'new' | 'learning' | 'unfamiliar' | 'familiar' | 'mastered'
export type Rating = 'forgot' | 'fuzzy' | 'known'
export type GradingMode = 'auto' | 'self'
export type SessionKind = 'recite' | 'drill' | 'review'
export type SessionStatus = 'in_progress' | 'completed' | 'abandoned'
export type ItemStatus = 'pending' | 'answered' | 'skipped'

/** 单词 / 词组的掌握状态行（对应 UserVocabularyState）。 */
export interface VocabState {
  itemId: number
  status: MasteryStatus
  step: number
  intervalDays: number
  /** ISO 日期时间字符串（UTC）。到期比较按上海日历日。 */
  dueAt: string
  repetitions: number
  correctCount: number
  lapseCount: number
  consecutiveCorrect: number
  wrongCount: number
  lastRating: Rating | null
  /** 最近一次推进档位的上海日历日（YYYY-MM-DD），同日只推进一次。 */
  lastAdvancedOn: string | null
  firstSeenAt: string
  lastReviewedAt: string | null
  lastWrongAt: string | null
  masteredAt: string | null
  masterySource: 'algorithm' | 'manual' | null
  algorithmVersion: string
}

/** 一条复习日志（只追加，幂等）。 */
export interface ReviewLog {
  clientEventId: string
  itemId: number
  gradingMode: GradingMode
  rating: Rating | null
  isCorrect: boolean | null
  userAnswer: string | null
  responseMs: number | null
  stepBefore: number | null
  stepAfter: number | null
  algorithmVersion: string
  createdAt: string
}

/** 背诵会话条目。 */
export interface StudySessionItem {
  /** 会话内自增 id（localStorage 用递增计数器模拟） */
  id: number
  itemId: number
  position: number
  status: ItemStatus
  /** 背诵：{ correct, rating }；练习：完整题面快照 */
  payload: Record<string, unknown>
  answeredAt: string | null
}

/** 背诵 / 专项练习共用的一次会话。 */
export interface StudySession {
  id: number
  kind: SessionKind
  scope: Record<string, unknown> | null
  studyDate: string
  status: SessionStatus
  items: StudySessionItem[]
  finishedAt: string | null
  createdAt: string
}

/** 句子翻译提交记录。 */
export interface SentenceSubmissionRecord {
  id: number
  sentenceId: number
  translation: string
  selfRating: 'mastered' | 'understood' | 'need_review' | null
  status: 'draft' | 'submitted'
  submittedAt: string | null
  createdAt: string
}

/** 真题专项练习提交记录。 */
export interface PracticeSubmissionRecord {
  id: number
  questionId: number
  translation: string
  selfRating: 'mastered' | 'understood' | 'need_review' | null
  status: 'draft' | 'submitted'
  submittedAt: string | null
  createdAt: string
}

/** 句子练习会话条目（题面快照 + 提交状态）。 */
export interface SentenceSessionItemRecord {
  id: number
  position: number
  sentenceId: number
  englishText: string
  chineseText: string
  explanation: string | null
  articleTitle: string
  sourceLabel: string
  vocabHints: Array<{
    item_id: number
    text: string
    meaning: string
    part_of_speech: string | null
    item_type: string
  }>
  userTranslation: string
  selfRating: 'mastered' | 'understood' | 'need_review' | null
  status: 'draft' | 'submitted'
  submittedAt: string | null
}

/** 句子练习会话。 */
export interface SentenceSessionRecord {
  id: number
  direction: 'en_to_zh' | 'zh_to_en'
  mode: string
  scope: Record<string, string | null> | null
  total: number
  status: 'in_progress' | 'completed'
  finishedAt: string | null
  createdAt: string
  items: SentenceSessionItemRecord[]
}

/** 真题专项练习会话条目（题面快照 + 提交状态）。 */
export interface PracticeSessionItemRecord {
  id: number
  position: number
  questionId: number
  title: string
  examType: string
  sourceType: string
  examYear: number | null
  examSession: string | null
  topic: string
  chineseText: string
  sourceName: string
  referenceTranslation: string | null
  referenceTranslationAuthorized: boolean
  userTranslation: string
  selfRating: 'mastered' | 'understood' | 'need_review' | null
  status: 'draft' | 'submitted'
  submittedAt: string | null
}

/** 真题专项练习会话。 */
export interface PracticeSessionRecord {
  id: number
  examType: string | null
  sourceType: string
  topic: string | null
  scope: Record<string, unknown> | null
  mode: string
  total: number
  status: 'in_progress' | 'completed'
  finishedAt: string | null
  createdAt: string
  items: PracticeSessionItemRecord[]
}

/** 单题自由练习记录（对应 TranslationAttempt）。 */
export interface PracticeAttemptRecord {
  id: number
  questionId: number
  status: 'draft' | 'submitted'
  answerText: string
  startedAt: string
  submittedAt: string | null
  createdAt: string
  updatedAt: string
}

/** 学习目标（对应 UserStudyGoal）。 */
export interface StudyGoals {
  dailyNewWords: number
  dailyReviewWords: number
  dailyDrillQuestions: number
  dailySentences: number
}

/** 学习设置（对应 UserStudySettings）。 */
export interface StudySettings {
  targetExamType: 'cet4' | 'cet6'
  dailyNewLimit: number
  dailyReviewLimit: number
}

/** localStorage 里的整份学习数据根对象。 */
export interface StudyData {
  schemaVersion: number
  /** 自增 id 计数器，用于生成新记录的 id */
  seq: number
  vocabStates: VocabState[]
  reviewLogs: ReviewLog[]
  studySessions: StudySession[]
  sentenceSubmissions: SentenceSubmissionRecord[]
  practiceSubmissions: PracticeSubmissionRecord[]
  sentenceSessions: SentenceSessionRecord[]
  practiceSessions: PracticeSessionRecord[]
  practiceAttempts: PracticeAttemptRecord[]
  goals: StudyGoals
  settings: StudySettings
}

export const DEFAULT_GOALS: StudyGoals = {
  dailyNewWords: 20,
  dailyReviewWords: 30,
  dailyDrillQuestions: 0,
  dailySentences: 0,
}

export const DEFAULT_SETTINGS: StudySettings = {
  targetExamType: 'cet4',
  dailyNewLimit: 20,
  dailyReviewLimit: 0,
}

/** 生成一份空的初始学习数据。 */
export function createEmptyStudyData(): StudyData {
  return {
    schemaVersion: 1,
    seq: 0,
    vocabStates: [],
    reviewLogs: [],
    studySessions: [],
    sentenceSubmissions: [],
    practiceSubmissions: [],
    sentenceSessions: [],
    practiceSessions: [],
    practiceAttempts: [],
    goals: { ...DEFAULT_GOALS },
    settings: { ...DEFAULT_SETTINGS },
  }
}
