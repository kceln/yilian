/** 后端统一响应结构，与 FastAPI 的 ApiResponse 对应 */
export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T | null
}

/** 统一分页返回体，与后端 PageData 对应 */
export interface PageData<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  pages: number
}

/** GET /api/v1/health */
export interface HealthData {
  status: string
  project: string
}

/** 数据库状态（连接串已由后端脱敏） */
export interface DatabaseInfo {
  connected: boolean
  dialect: string
  url_masked: string
  error: string | null
}

/** GET /api/v1/ */
export interface ProjectInfo {
  name: string
  name_cn: string
  version: string
  environment: string
  api_prefix: string
  docs_url: string
  database: DatabaseInfo
}
