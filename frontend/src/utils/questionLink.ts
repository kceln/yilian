import type { AuthorizationStatus } from '@/types/practice'

/**
 * 题目详情页的链接。
 *
 * 私人材料（`internal_only`）与公开题库在路由上就是两个不同的入口，
 * 所以「从练习记录点回原题」必须按授权状态分流：
 * 私人题的 slug 在公开路径里查不到，跳过去只会拿到 404。
 */
export function questionDetailPath(
  slug: string,
  authorizationStatus?: AuthorizationStatus,
): string {
  const base =
    authorizationStatus === 'internal_only'
      ? '/practice/mine'
      : '/practice/questions'
  return `${base}/${encodeURIComponent(slug)}`
}
