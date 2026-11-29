/** 综合学习报告数据结构，与后端 app/schemas/report.py 保持一致 */

export interface TopicStats {
  topic: string
  label: string
  total: number
  learned: number
  mastered: number
  familiar: number
  review_due: number
  weak: number
  is_weak_topic: boolean
}

export interface TrendPoint {
  date: string
  recite: number
  drill: number
  sentence: number
  practice: number
}

export interface MasteryTrendPoint {
  date: string
  mastered: number
}

export interface WrongItem {
  item_id: number
  display_text: string
  wrong_times: number
}

export interface StaleItem {
  item_id: number
  display_text: string
  status: string
  days_since: number
}

export interface TodayTask {
  kind: string
  title: string
  count: number
  route: string
  description: string
}

export interface GoalProgress {
  new_words_done: number
  review_done: number
  drill_done: number
  sentence_done: number
  practice_done: number
}

export interface ReportCounts {
  learned_words: number
  mastered_words: number
  familiar_words: number
  learning_words: number
  unfamiliar_words: number
  review_due: number
  wrong_words: number
  new_words_range: number
  recite_range: number
  drill_range: number
  sentence_range: number
  practice_range: number
  drill_answers_total: number
  drill_correct_total: number
  drill_accuracy: number | null
  sentence_total: number
  practice_total: number
  completed_sessions: number
}

export interface ReportOut {
  range: string
  today: string
  timezone: string
  has_duration_data: boolean
  daily_duration_minutes: number | null
  counts: ReportCounts
  topics: TopicStats[]
  weak_topics: TopicStats[]
  recent_wrong_items: WrongItem[]
  stale_items: StaleItem[]
  daily_trend: TrendPoint[]
  mastery_trend: MasteryTrendPoint[]
  tasks: TodayTask[]
  goals: Record<string, number>
  goal_progress: GoalProgress
}

export interface StudyGoal {
  daily_new_words: number
  daily_review_words: number
  daily_drill_questions: number
  daily_sentences: number
}
