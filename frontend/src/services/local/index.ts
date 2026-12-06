/**
 * 本地数据服务层统一入口。
 *
 * 页面 / 视图通过这里导入服务，不直接碰 localStorage。
 * 分层：
 * - storageService：底层安全读写
 * - studyStore：整份学习数据的读写/迁移/损坏恢复
 * - reviewAlgorithm：间隔复习算法（纯函数）
 * - vocabularyData：静态词汇内容（打包进产物）
 * - studyStorage：词汇学习状态领域操作
 * - backupService：备份/导入/清空
 *
 * 注意：reviewAlgorithm 与 studyData 都导出了 MasteryStatus / Rating，
 * 这里显式只从 studyData 再导出，避免命名冲突。
 */

export * from './storageService'
export * from './storageKeys'
export * from './studyData'
export * from './studyStore'
export { applyRating, dueAtFor, dueBeforeTomorrow, todayStr, INTERVALS, ALGORITHM_VERSION } from './reviewAlgorithm'
export type { ReviewOutcome, ApplyRatingInput } from './reviewAlgorithm'
export * from './vocabularyData'
export * from './studyStorage'
export * from './studySessionService'
export * from './studyStatsService'
export * from './drillService'
export * from './practiceData'
export * from './practiceSessionService'
export * from './practiceService'
export * from './sentenceSessionService'
export * from './reportService'
export * from './backupService'
