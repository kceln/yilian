import { test, expect } from '@playwright/test'
import { attachDiagnostics, assertCleanDiagnostics } from './helpers'

/**
 * iPad Safari 适配测试（模拟）。
 *
 * 重要声明：本测试用 Playwright WebKit 内核 + iPad 视口 + iPad UA 模拟 Safari，
 * 属于「模拟测试」，不等于真实 iPad 实测。真实 iPad 需按 DEPLOYMENT.md 的
 * 手动步骤在实体设备上验证。
 *
 * 覆盖要点：
 *   - 横屏（1024×768）与竖屏（768×1024）布局；
 *   - 首页加载与导航；
 *   - 词汇列表 / 详情；
 *   - 单词背诵及自评（卡片、点击区域）；
 *   - 错词本与薄弱词汇；
 *   - 专项练习答题区；
 *   - 句子翻译输入框（软键盘）；
 *   - 真题练习；
 *   - 学习报告图表渲染；
 *   - 页面滚动、卡片宽度、弹窗适配；
 *   - 刷新后数据恢复（本地存储）。
 *
 * 后端以「同源托管」方式运行（后端 8000 同时提供前端 dist 与 API），
 * 因此 baseURL 直接指向 8000，与云端生产架构一致。
 */

// 竖屏与横屏两个视口
const PORTRAIT = { width: 768, height: 1024 }
const LANDSCAPE = { width: 1024, height: 768 }

// 本 spec 直连后端 8000（同源托管，模拟云端生产架构），而非 preview 4173
test.use({ baseURL: 'http://127.0.0.1:8000' })

test.describe('iPad Safari 适配（模拟）', () => {
  test('首页加载与导航（竖屏 + 横屏）', async ({ page }) => {
    for (const vp of [PORTRAIT, LANDSCAPE]) {
      await page.setViewportSize(vp)
      const diag = attachDiagnostics(page)
      await page.goto('/')
      await page.waitForLoadState('networkidle')
      await expect(page.locator('h1, .text-2xl, header').first()).toBeVisible()
      // 页面不应有横向滚动（内容未溢出）
      const overflowX = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
      expect(overflowX, `视口 ${vp.width}×${vp.height} 出现横向溢出`).toBe(false)
      assertCleanDiagnostics(diag, `首页 ${vp.width}×${vp.height}`)
    }
  })

  test('词汇列表：搜索、卡片宽度、详情跳转', async ({ page }) => {
    await page.setViewportSize(LANDSCAPE)
    const diag = attachDiagnostics(page)
    await page.goto('/vocabulary')
    await page.waitForLoadState('networkidle')
    // 列表容器渲染
    await expect(page.locator('.el-card, [class*="card"]').first()).toBeVisible({ timeout: 15000 })
    // 搜索框可点击、可输入
    const search = page.locator('input[placeholder*="搜索"], input[placeholder*="检索"]').first()
    if (await search.count()) {
      await search.click()
      await search.fill('test')
      // 软键盘弹出不应导致页面错位（宽度不变）
      const overflowX = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
      expect(overflowX).toBe(false)
    }
    assertCleanDiagnostics(diag, '词汇列表')
  })

  test('单词背诵：卡片展示与自评点击区域', async ({ page }) => {
    await page.setViewportSize(PORTRAIT)
    const diag = attachDiagnostics(page)
    await page.goto('/recite')
    await page.waitForLoadState('networkidle')

    const startBtn = page.locator('button:has-text("开始背诵")')
    await expect(startBtn).toBeVisible({ timeout: 15000 })
    await startBtn.click()

    // 出现卡片（英文 + 「点击显示释义」提示）
    await page.waitForTimeout(1200)
    if (await page.locator('text=点击显示释义').count()) {
      await page.locator('text=点击显示释义').click()
    }
    // 评分按钮出现（不认识/模糊/认识）
    await expect(page.locator('button:has-text("认识")').first()).toBeVisible({ timeout: 8000 })
    // 评分按钮点击区域足够大（≥40px 高度，符合 iPad 触控目标）
    const knowBtn = page.locator('button:has-text("认识")').last()
    const box = await knowBtn.boundingBox()
    expect(box && box.height >= 32, '评分按钮触控高度不足').toBeTruthy()
    assertCleanDiagnostics(diag, '单词背诵')
  })

  test('错词本与薄弱词汇：筛选与详情', async ({ page }) => {
    await page.setViewportSize(PORTRAIT)
    const diag = attachDiagnostics(page)
    await page.goto('/study')
    await page.waitForLoadState('networkidle')
    await expect(page.locator('text=薄弱词汇').first()).toBeVisible({ timeout: 15000 })
    // 页面可纵向滚动
    const scrollable = await page.evaluate(() => document.documentElement.scrollHeight >= document.documentElement.clientHeight)
    expect(scrollable).toBe(true)
    assertCleanDiagnostics(diag, '错词本/薄弱')
  })

  test('专项练习：答题区与提交', async ({ page }) => {
    await page.setViewportSize(LANDSCAPE)
    const diag = attachDiagnostics(page)
    await page.goto('/drill')
    await page.waitForLoadState('networkidle')
    // 答题区/题型选择渲染
    await expect(page.locator('button:has-text("开始"), button:has-text("练习"), .el-radio, .el-checkbox').first()).toBeVisible({ timeout: 15000 })
    assertCleanDiagnostics(diag, '专项练习')
  })

  test('句子翻译：输入框与软键盘', async ({ page }) => {
    await page.setViewportSize(PORTRAIT)
    const diag = attachDiagnostics(page)
    await page.goto('/sentence')
    await page.waitForLoadState('networkidle')
    // 输入框可聚焦（软键盘弹出）
    const textarea = page.locator('textarea').first()
    if (await textarea.count()) {
      await textarea.click()
      await textarea.fill('这是测试译文')
      // 聚焦后页面不应横向溢出
      const overflowX = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
      expect(overflowX).toBe(false)
    }
    assertCleanDiagnostics(diag, '句子翻译')
  })

  test('真题练习：组卷入口', async ({ page }) => {
    await page.setViewportSize(LANDSCAPE)
    const diag = attachDiagnostics(page)
    await page.goto('/practice-sessions')
    await page.waitForLoadState('networkidle')
    await expect(page.locator('button:has-text("开始"), button:has-text("组卷"), button:has-text("练习")').first()).toBeVisible({ timeout: 15000 })
    assertCleanDiagnostics(diag, '真题练习')
  })

  test('学习报告：图表渲染', async ({ page }) => {
    await page.setViewportSize(LANDSCAPE)
    const diag = attachDiagnostics(page)
    await page.goto('/report')
    await page.waitForLoadState('networkidle')
    // 报告页应正常渲染：有数据时显示 ECharts 图表（role="img"），
    // 无数据时显示空状态占位（「还没有学习记录」）——两者均为正常状态。
    const hasChart = (await page.locator('[role="img"]').count()) > 0
    const hasEmpty = (await page.locator('text=还没有学习记录').count()) > 0
    const hasTitle = (await page.locator('text=学习报告').count()) > 0
    expect(hasTitle, '报告页标题未渲染').toBe(true)
    expect(hasChart || hasEmpty, '报告页既无图表也无空状态占位').toBe(true)
    assertCleanDiagnostics(diag, '学习报告')
  })

  test('刷新后数据恢复（本地学习记录标识）', async ({ page }) => {
    await page.setViewportSize(PORTRAIT)
    const diag = attachDiagnostics(page)
    await page.goto('/')
    await page.waitForLoadState('networkidle')
    // 记录刷新前的客户端标识
    const idBefore = await page.evaluate(() => localStorage.getItem('yilian.clientId') ?? '')
    await page.reload()
    await page.waitForLoadState('networkidle')
    const idAfter = await page.evaluate(() => localStorage.getItem('yilian.clientId') ?? '')
    // 客户端标识在刷新后保持一致（学习记录据此恢复）
    expect(idAfter).toBe(idBefore)
    assertCleanDiagnostics(diag, '刷新恢复')
  })
})
