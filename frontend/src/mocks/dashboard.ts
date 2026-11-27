/**
 * 首页演示数据。
 *
 * ⚠️ 全部为演示用途，不代表任何真实用户的学习记录。
 * 接入后端时，把本文件替换为 `@/api/modules/dashboard` 的接口调用即可，
 * 数据结构已由 `@/types/dashboard` 固定，UI 层无需改动。
 */

import type {
  ContinueLearningData,
  QuickActionItem,
  StatItem,
  TodayPlanData,
  TopicMasteryItem,
  TrendPoint,
} from '@/types/dashboard'

/** 全局标注：所有首页数据均为演示数据 */
export const IS_DEMO_DATA = true

/** 学习数据概览 */
export const statsOverview: StatItem[] = [
  {
    key: 'duration',
    label: '累计学习时长',
    value: '12.5',
    unit: '小时',
    hint: '比上周多 1.8 小时',
    icon: 'timer',
    tone: 'primary',
  },
  {
    key: 'practice',
    label: '完成练习',
    value: '36',
    unit: '次',
    hint: '其中整段翻译 12 次',
    icon: 'edit',
    tone: 'info',
  },
  {
    key: 'vocabulary',
    label: '词汇积累',
    value: '286',
    unit: '个',
    hint: '近 7 天新增 42 个',
    icon: 'collection',
    tone: 'warning',
  },
  {
    key: 'accuracy',
    label: '最近练习正确率',
    value: '82',
    unit: '%',
    hint: '较上次提升 4%',
    icon: 'trend',
    tone: 'success',
  },
]

/** 今日学习计划 */
export const todayPlan: TodayPlanData = {
  targetMinutes: 45,
  tasks: [
    {
      id: 'task-article',
      title: '学习一篇中国文化主题文章',
      duration: 15,
      status: 'done',
    },
    {
      id: 'task-vocab',
      title: '复习 20 个重点词汇',
      duration: 10,
      status: 'doing',
    },
    {
      id: 'task-translate',
      title: '完成一段翻译练习',
      duration: 20,
      status: 'todo',
    },
  ],
}

/** 继续学习 */
export const continueLearning: ContinueLearningData = {
  topic: '中国传统文化',
  title: 'Chinese Tea Culture: More Than a Drink',
  summary:
    '从茶的起源讲到待客之道，梳理常用于四六级翻译的文化类表达与句式。',
  progress: 45,
  lastStudied: '昨天 20:14',
}

/** 最近 7 天学习时长（分钟） */
export const learningTrend: TrendPoint[] = [
  { date: '11-11', minutes: 25 },
  { date: '11-12', minutes: 40 },
  { date: '11-13', minutes: 18 },
  { date: '11-14', minutes: 52 },
  { date: '11-15', minutes: 35 },
  { date: '11-16', minutes: 60 },
  { date: '11-17', minutes: 22 },
]

/** 主题掌握情况 */
export const topicMastery: TopicMasteryItem[] = [
  { name: '中国传统文化', percent: 78, tone: 'primary' },
  { name: '中国历史', percent: 62, tone: 'info' },
  { name: '社会发展', percent: 55, tone: 'warning' },
  { name: '科技创新', percent: 41, tone: 'danger' },
]

/** 快捷入口 */
export const quickActions: QuickActionItem[] = [
  {
    key: 'practice',
    title: '开始翻译练习',
    desc: '按主题逐句打磨译文',
    icon: 'edit',
  },
  {
    key: 'papers',
    title: '查看真题',
    desc: '历年四六级翻译真题',
    icon: 'document',
  },
  {
    key: 'vocabulary',
    title: '复习生词',
    desc: '按遗忘曲线巩固记忆',
    icon: 'collection',
  },
]
