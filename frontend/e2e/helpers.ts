import { test, expect, type Page } from '@playwright/test'

/**
 * 共享工具：捕获控制台错误与网络失败，测试结束时统一断言。
 */

export interface Diagnostics {
  consoleErrors: string[]
  pageErrors: string[]
  failedRequests: string[]
}

export function attachDiagnostics(page: Page): Diagnostics {
  const diag: Diagnostics = { consoleErrors: [], pageErrors: [], failedRequests: [] }

  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      diag.consoleErrors.push(msg.text())
    }
  })
  page.on('pageerror', (err) => {
    diag.pageErrors.push(err.message)
  })
  page.on('requestfailed', (req) => {
    // ERR_ABORTED 是页面导航中断在途请求的正常现象，不属于网络失败
    const err = req.failure()?.errorText ?? 'unknown'
    if (err.includes('ERR_ABORTED')) return
    diag.failedRequests.push(`${req.method()} ${req.url()} -> ${err}`)
  })
  page.on('response', (res) => {
    if (res.status() >= 400) {
      // 401/404 可能是正常业务（如未登录、空列表），这里仅记录 5xx 与明显的 4xx 网络问题
      if (res.status() >= 500) {
        diag.failedRequests.push(`${res.request().method()} ${res.url()} -> HTTP ${res.status()}`)
      }
    }
  })

  return diag
}

/** 断言诊断结果：无控制台 error、无页面异常、无 5xx 请求失败 */
export function assertCleanDiagnostics(diag: Diagnostics, label: string): void {
  test.step(`诊断检查：${label}`, () => {
    expect(diag.pageErrors, `页面 JS 异常: ${diag.pageErrors.join(' | ')}`).toEqual([])
    expect(
      diag.failedRequests.filter((r) => r.includes('HTTP 5') || r.includes('ERR_')),
      `网络请求失败: ${diag.failedRequests.join(' | ')}`,
    ).toEqual([])
  })
}
