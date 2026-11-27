/** 首页 Dashboard 的数据结构定义（与 UI 解耦，便于后端接入时替换数据源） */

/** 统计卡片与进度条色调 */
export type Tone = 'primary' | 'info' | 'warning' | 'success' | 'danger'

/** 任务状态 */
export type TaskStatus = 'done' | 'doing' | 'todo'

/** 学习数据概览单卡 */
export interface StatItem {
  key: string
  label: string
  value: string
  unit: string
  hint: string
  /** 图标标识，由视图层映射为具体图标组件 */
  icon: string
  tone: Tone
}

/** 今日计划中的单个任务 */
export interface PlanTask {
  id: string
  title: string
  /** 预计学习时长（分钟） */
  duration: number
  status: TaskStatus
}

/** 今日学习计划 */
export interface TodayPlanData {
  tasks: PlanTask[]
  /** 今日目标总时长（分钟） */
  targetMinutes: number
}

/** 继续学习卡片 */
export interface ContinueLearningData {
  topic: string
  title: string
  summary: string
  /** 学习进度百分比 0-100 */
  progress: number
  lastStudied: string
}

/** 学习趋势单点 */
export interface TrendPoint {
  date: string
  /** 学习时长（分钟） */
  minutes: number
}

/** 主题掌握情况 */
export interface TopicMasteryItem {
  name: string
  /** 掌握度百分比 0-100 */
  percent: number
  tone: Tone
}

/** 快捷入口 */
export interface QuickActionItem {
  key: string
  title: string
  desc: string
  icon: string
}
