import { httpGet } from '@/api/request'
import type { HealthData, ProjectInfo } from '@/types/api'

/**
 * 系统级接口。
 * 所有接口按业务域拆分到 api/modules 下，组件不直接拼 URL。
 */
export const systemApi = {
  /** 服务健康检查 */
  health: () => httpGet<HealthData>('/health'),
  /** 项目基本信息 + 数据库状态 */
  info: () => httpGet<ProjectInfo>('/'),
}
