import { test, expect } from '@playwright/test'
import { attachDiagnostics } from './helpers'

/**
 * 响应式布局检查：桌面 / 平板 / 手机三个视口。
 * 通过 playwright.config.ts 的 projects 区分视口。
 * 重点检查导航、侧边栏、卡片、表格、筛选器、答题区、图表、弹窗是否溢出或遮挡。
 */

const PAGES_TO_CHECK: Array<{ path: string; label: string }> = [
  { path: '/#/', label: '首页' },
  { path: '/#/vocabulary', label: '词汇列表' },
  { path: '/#/study', label: '词汇学习中心' },
  { path: '/#/report', label: '学习报告' },
  { path: '/#/sentence', label: '句子翻译' },
  { path: '/#/drill', label: '专项练习' },
  { path: '/#/practice-sessions', label: '真题专项' },
]

test.describe('响应式布局', () => {
  for (const { path, label } of PAGES_TO_CHECK) {
    test(`布局检查：${label} (${path})`, async ({ page }) => {
      const diag = attachDiagnostics(page)
      await page.goto(path)
      await page.waitForTimeout(1200)

      // 无页面级异常
      expect(diag.pageErrors).toEqual([])

      // 检测横向溢出：body 滚动宽度不应超过视口宽度（允许少量误差）
      const overflow = await page.evaluate(() => {
        const doc = document.documentElement
        return {
          scrollWidth: doc.scrollWidth,
          clientWidth: doc.clientWidth,
        }
      })
      // 横向溢出超过 1px 视为布局问题（排除滚动条本身）
      expect(
        overflow.scrollWidth,
        `${label} 存在横向溢出: scrollWidth=${overflow.scrollWidth} > clientWidth=${overflow.clientWidth}`,
      ).toBeLessThanOrEqual(overflow.clientWidth + 1)

      // 主体内容可见
      await expect(page.locator('body')).toBeVisible()
    })
  }

  test('手机视口下导航抽屉可用', async ({ page }) => {
    // 抽屉式导航仅在 <768px（手机）出现；桌面/平板用固定侧边栏，跳过
    const viewport = page.viewportSize()
    test.skip(viewport === null || viewport.width >= 768, '仅手机视口存在抽屉导航')

    const diag = attachDiagnostics(page)
    await page.goto('/')
    await page.waitForTimeout(800)

    // 手机端汉堡菜单按钮
    const menuBtn = page.locator('button[aria-label="打开导航菜单"]')
    await expect(menuBtn).toBeVisible()
    await menuBtn.click()
    await page.waitForTimeout(600)

    // 抽屉中出现导航项（in-drawer 模式下文字可见）
    const drawer = page.locator('.el-drawer')
    await expect(drawer).toBeVisible()
    await expect(drawer.locator('text=词汇学习').first()).toBeVisible()

    expect(diag.pageErrors).toEqual([])
  })
})
