/**
 * 业务请求错误。
 * 额外携带 HTTP 状态码，让页面能区分「资源不存在(404)」与「网络/服务异常」，
 * 从而给出不同的界面状态，而不是把所有失败都提示成同一句话。
 *
 * 独立成文件是为了让纯前端模块（practice.ts 等）只依赖这个纯 Error 子类，
 * 不必连带引入 axios 及其拦截器逻辑。
 */
export class ApiError extends Error {
  readonly status: number | undefined

  constructor(message: string, status?: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}
