/**
 * 本地存储 key 的统一登记。
 *
 * 所有 key 使用 "yilian_cet_" 前缀，集中在此定义，避免散落到各页面。
 * 静态词汇内容（词汇库、题目）不作为学习数据写入 localStorage，
 * 而是打包进构建产物（见 src/data/），这里只管「用户自己的学习记录」。
 */

const PREFIX = 'yilian_cet_'

export const STORAGE_KEYS = {
  /** 学习数据总根：一个 key 存整份学习记录（含 schemaVersion） */
  root: `${PREFIX}study_data`,

  /** 学习设置（每日新词量、复习上限等） */
  settings: `${PREFIX}settings`,

  /** 学习目标（每日计划量） */
  goals: `${PREFIX}goals`,

  /** 匿名设备标识（沿用原有 clientId，独立前缀不冲突） */
  clientId: 'yilian.clientId',
} as const

/** 学习数据结构的当前 schema 版本。结构变更时必须递增并补迁移。 */
export const SCHEMA_VERSION = 1
