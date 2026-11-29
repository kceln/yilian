/** 内容管理后台 API 模块。

管理接口需要 HTTP Basic Auth（Authorization 头）。这里用一个独立的
axios 实例，自动带上从 localStorage 读到的管理员凭据；全局 request 实例
只带匿名 X-Client-Id，两者互不干扰。
 */

import axios, { type AxiosInstance } from 'axios'

import { ApiError } from '@/api/request'
import type { ApiResponse, PageData } from '@/types/api'
import type {
  AdminAuditLog,
  AdminBatchPreview,
  AdminItemEditIn,
  AdminLoginInfo,
  AdminSource,
  AdminVocabularyDetail,
  AdminVocabularyListItem,
  AdminVocabularyQuery,
  AdminVocabularyStats,
} from '@/types/admin'

const AUTH_KEY = 'yilian_admin_auth'

export interface AdminCredential {
  username: string
  password: string
}

/** 读取已保存的管理员凭据（Base64，仅存于浏览器，服务端只存密码哈希） */
export function getAdminCredential(): AdminCredential | null {
  try {
    const raw = localStorage.getItem(AUTH_KEY)
    if (!raw) return null
    const decoded = atob(raw)
    const idx = decoded.indexOf(':')
    if (idx <= 0) return null
    return { username: decoded.slice(0, idx), password: decoded.slice(idx + 1) }
  } catch {
    return null
  }
}

/** 保存管理员凭据到浏览器（Base64 编码，非加密，仅便于后续请求携带） */
export function saveAdminCredential(cred: AdminCredential): void {
  localStorage.setItem(AUTH_KEY, btoa(`${cred.username}:${cred.password}`))
}

export function clearAdminCredential(): void {
  localStorage.removeItem(AUTH_KEY)
}

export function hasAdminCredential(): boolean {
  return getAdminCredential() !== null
}

const adminRequest: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? '/api/v1',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

adminRequest.interceptors.request.use((config) => {
  const cred = getAdminCredential()
  if (cred) {
    const token = btoa(`${cred.username}:${cred.password}`)
    config.headers.set('Authorization', `Basic ${token}`)
  }
  return config
})

// 与全局 request 保持一致：把后端统一响应结构里的 message 提取出来，
// 而不是把 axios 默认的英文错误（如 "Request failed with status code 401"）直接抛给页面。
adminRequest.interceptors.response.use(
  (response) => {
    const body = response.data as ApiResponse
    if (body && typeof body.code === 'number' && body.code !== 200) {
      return Promise.reject(new ApiError(body.message || '请求失败', response.status))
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

function unwrap<T>(data: ApiResponse<T>): T {
  return data.data as T
}

export const adminApi = {
  /** 当前管理员信息（也用于校验凭据是否有效） */
  me: async (): Promise<AdminLoginInfo> => {
    const { data } = await adminRequest.get<ApiResponse<AdminLoginInfo>>('/admin/me')
    return unwrap(data)
  },

  stats: async (): Promise<AdminVocabularyStats> => {
    const { data } = await adminRequest.get<ApiResponse<AdminVocabularyStats>>(
      '/admin/vocabulary/stats',
    )
    return unwrap(data)
  },

  list: async (query: AdminVocabularyQuery): Promise<PageData<AdminVocabularyListItem>> => {
    const { data } = await adminRequest.get<
      ApiResponse<PageData<AdminVocabularyListItem>>
    >('/admin/vocabulary', { params: query })
    return unwrap(data)
  },

  detail: async (itemId: number): Promise<AdminVocabularyDetail> => {
    const { data } = await adminRequest.get<ApiResponse<AdminVocabularyDetail>>(
      `/admin/vocabulary/${itemId}`,
    )
    return unwrap(data)
  },

  edit: async (itemId: number, body: AdminItemEditIn): Promise<AdminVocabularyDetail> => {
    const { data } = await adminRequest.put<ApiResponse<AdminVocabularyDetail>>(
      `/admin/vocabulary/${itemId}`,
      body,
    )
    return unwrap(data)
  },

  approve: async (itemId: number, note?: string): Promise<AdminVocabularyDetail> => {
    const { data } = await adminRequest.post<ApiResponse<AdminVocabularyDetail>>(
      `/admin/vocabulary/${itemId}/approve`,
      { note },
    )
    return unwrap(data)
  },

  publish: async (itemId: number, note?: string): Promise<AdminVocabularyDetail> => {
    const { data } = await adminRequest.post<ApiResponse<AdminVocabularyDetail>>(
      `/admin/vocabulary/${itemId}/publish`,
      { note },
    )
    return unwrap(data)
  },

  reject: async (itemId: number, note?: string): Promise<AdminVocabularyDetail> => {
    const { data } = await adminRequest.post<ApiResponse<AdminVocabularyDetail>>(
      `/admin/vocabulary/${itemId}/reject`,
      { note },
    )
    return unwrap(data)
  },

  unpublish: async (itemId: number, note?: string): Promise<AdminVocabularyDetail> => {
    const { data } = await adminRequest.post<ApiResponse<AdminVocabularyDetail>>(
      `/admin/vocabulary/${itemId}/unpublish`,
      { note },
    )
    return unwrap(data)
  },

  markReview: async (itemId: number, note?: string): Promise<AdminVocabularyDetail> => {
    const { data } = await adminRequest.post<ApiResponse<AdminVocabularyDetail>>(
      `/admin/vocabulary/${itemId}/mark-review`,
      { note },
    )
    return unwrap(data)
  },

  batchPreview: async (query: {
    item_type?: string
    topic?: string
    exam_type?: string
    review_status?: string
  }): Promise<AdminBatchPreview> => {
    const { data } = await adminRequest.get<ApiResponse<AdminBatchPreview>>(
      '/admin/vocabulary-batch/preview',
      { params: query },
    )
    return unwrap(data)
  },

  batchPublish: async (ids: number[], note?: string): Promise<{ published: number }> => {
    const { data } = await adminRequest.post<ApiResponse<{ published: number }>>(
      '/admin/vocabulary-batch/publish',
      { ids, note },
    )
    return unwrap(data)
  },

  sources: async (): Promise<AdminSource[]> => {
    const { data } = await adminRequest.get<ApiResponse<AdminSource[]>>('/admin/sources')
    return unwrap(data)
  },

  auditLogs: async (query: {
    item_id?: number
    page?: number
    page_size?: number
  }): Promise<PageData<AdminAuditLog>> => {
    const { data } = await adminRequest.get<ApiResponse<PageData<AdminAuditLog>>>(
      '/admin/audit-logs',
      { params: query },
    )
    return unwrap(data)
  },
}
