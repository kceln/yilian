import axios, { type AxiosInstance } from 'axios'

import type { ApiResponse } from '@/types/api'
import { getClientId } from '@/utils/clientId'

/**
 * 业务请求错误。
 * 额外携带 HTTP 状态码，让页面能区分「资源不存在(404)」与「网络/服务异常」，
 * 从而给出不同的界面状态，而不是把所有失败都提示成同一句话。
 */
export class ApiError extends Error {
  readonly status: number | undefined

  constructor(message: string, status?: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

/**
 * 全局 Axios 实例。
 * baseURL 走 /api/v1，开发环境由 Vite 代理转发到后端，生产环境由网关转发，
 * 前端代码因此不需要关心后端地址，也不会暴露任何密钥。
 */
const request: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? '/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

request.interceptors.request.use((config) => {
  // 匿名练习标识：所有请求都带上，练习相关接口据此区分是谁的记录。
  // 未接入账号体系，这个值不是凭据，前端也不做任何鉴权判断。
  config.headers.set('X-Client-Id', getClientId())
  return config
})

request.interceptors.response.use(
  (response) => {
    const body = response.data as ApiResponse
    // 后端约定：code !== 200 视为业务失败
    if (body && typeof body.code === 'number' && body.code !== 200) {
      return Promise.reject(
        new ApiError(body.message || '请求失败', response.status),
      )
    }
    return response
  },
  (error) => {
    const status = error?.response?.status as number | undefined
    const serverMessage = error?.response?.data?.message as string | undefined
    const message =
      serverMessage ??
      (status === 404
        ? '请求的内容不存在'
        : (error?.message as string | undefined)) ??
      '网络异常，请检查后端服务'
    return Promise.reject(new ApiError(message, status))
  },
)

/** GET 请求，直接返回统一响应体 */
export async function httpGet<T>(
  url: string,
  params?: object,
): Promise<ApiResponse<T>> {
  const { data } = await request.get<ApiResponse<T>>(url, { params })
  return data
}

/**
 * POST 请求，直接返回统一响应体。
 *
 * `timeout` 单独可配的原因：全局超时是 10 秒，但 AI 批改要等模型返回，
 * 几十秒是正常情况。如果沿用全局超时，页面会在模型还没答完时就报「网络异常」，
 * 用户会以为功能坏了。批改接口显式传更长的超时。
 */
export async function httpPost<T, P = unknown>(
  url: string,
  payload?: P,
  options?: { timeout?: number },
): Promise<ApiResponse<T>> {
  const { data } = await request.post<ApiResponse<T>>(url, payload, options)
  return data
}

/** PUT 请求，直接返回统一响应体 */
export async function httpPut<T, P = unknown>(
  url: string,
  payload?: P,
): Promise<ApiResponse<T>> {
  const { data } = await request.put<ApiResponse<T>>(url, payload)
  return data
}

/**
 * 发送一个「尽力而为」的请求：用于页面关闭前的草稿保存。
 * 用 keepalive 让浏览器在卸载页面后仍把请求发出去，失败也不阻塞用户。
 */
export function sendKeepaliveJson(url: string, payload: unknown): void {
  const body = JSON.stringify(payload)
  void fetch(`${import.meta.env.VITE_API_BASE_URL ?? '/api/v1'}${url}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'X-Client-Id': getClientId(),
    },
    body,
    keepalive: true,
  }).catch(() => {
    // 页面正在卸载，这里没有可靠的方式提示用户，静默失败即可
  })
}

export default request
