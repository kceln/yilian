# API 约定

## 统一响应结构

所有接口（含错误响应）统一返回三段式结构：

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | number | 业务状态码，与 HTTP 状态码保持一致 |
| `message` | string | 提示信息，成功固定为 `success` |
| `data` | object \| null | 业务数据 |

### 对应实现

- 后端：`backend/app/core/response.py` 中的 `ApiResponse[T]`
- 前端：`frontend/src/types/api.ts` 中的 `ApiResponse<T>`

### 错误处理

| 场景 | HTTP | code | message |
| --- | --- | --- | --- |
| 业务成功 | 200 | 200 | `success` |
| 路由不存在 | 404 | 404 | 原始 detail |
| 参数校验失败 | 422 | 422 | `参数校验失败`，`data` 为错误详情数组 |
| 未捕获异常 | 500 | 500 | `服务器内部错误` |

---

## 版本策略

- 所有业务接口挂载在 `/api/v1` 前缀下。
- 破坏性变更时新增 `/api/v2`，v1 保留至少一个大版本周期。
- 前缀集中定义在 `app/core/config.py` 的 `API_V1_PREFIX`，新增版本时同步修改前端 `VITE_API_BASE_URL`。

---

## 命名约定

| 项目 | 约定 | 示例 |
| --- | --- | --- |
| URL 路径 | 小写 + 中划线，名词复数 | `/translation-articles` |
| 查询参数 | 小驼峰 | `?pageSize=20` |
| JSON 字段 | 小写下划线（与 Python 一致） | `created_at` |
| 接口函数 | 动词 + 名词 | `get_article_list` |

---

## 前端调用约定

- 统一使用 `@/api/request.ts` 导出的 `httpGet` / `httpPost`。
- 按业务域在 `@/api/modules/` 下新建文件，例如 `article.ts`、`exercise.ts`。
- 组件内只调用 `xxxApi.method()`，不直接写 URL，不直接 import axios。
- 开发环境通过 Vite 代理转发 `/api`，生产环境由网关转发，前端不感知后端地址。
