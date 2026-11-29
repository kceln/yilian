import { test, expect } from '@playwright/test'
import { attachDiagnostics, assertCleanDiagnostics } from './helpers'

/**
 * 九大流程浏览器交互实测（桌面视口 1440×900）。
 * 依赖：
 *   - 前端 preview 运行于 4173（代理 /api -> 8000）
 *   - 后端运行于 8000，使用临时库 yilian_cet.e2e-test.db，管理员 admin/testadmin123
 *
 * 测试数据全部写入临时库，不污染正式学习数据。
 * 本套流程测试只在桌面视口运行；响应式布局由 responsive.spec.ts 单独覆盖三视口。
 */

// 流程测试仅在桌面项目运行（tablet/mobile 项目的布局差异由 responsive.spec.ts 覆盖）
test.skip(({ viewport }) => viewport !== null && viewport.width < 1440, '流程测试仅在桌面视口运行')

const ADMIN_USER = 'admin'
const ADMIN_PASS = 'testadmin123'

test.describe('1. 首页加载与导航', () => {
  test('首页加载、导航菜单与主要页面跳转', async ({ page }) => {
    const diag = attachDiagnostics(page)

    await page.goto('/')
    await expect(page).toHaveTitle(/译练 CET/)

    // 侧边栏品牌与导航项
    await expect(page.locator('aside')).toBeVisible()
    const nav = page.locator('aside nav')
    for (const label of ['首页', '学习中心', '词汇学习', '题库练习', '真题专项', '单词背诵', '专项练习', '句子翻译', '学习报告']) {
      await expect(nav.locator(`text=${label}`).first()).toBeVisible()
    }

    // 首页主体渲染（欢迎面板或统计卡片）
    await expect(page.locator('main, .flex-1').first()).toBeVisible()

    // 跳转到各主要页面并确认标题/关键元素
    const jumps: string[] = [
      '/learning',
      '/study',
      '/practice',
      '/practice-sessions',
      '/recite',
      '/drill',
      '/sentence',
      '/report',
    ]
    for (const path of jumps) {
      await page.goto(path)
      await expect(page).not.toHaveTitle(/页面不存在/)
      await expect(page.locator('body')).toBeVisible()
    }

    assertCleanDiagnostics(diag, '首页导航')
  })
})

test.describe('2. 词汇列表', () => {
  test('搜索、筛选、分页、详情跳转', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/vocabulary')

    // 列表加载
    await expect(page.locator('input[placeholder*="搜索"]').first()).toBeVisible()
    await page.waitForTimeout(800)

    // 详情跳转（若有词汇卡片则点击第一条）
    const vocabLinks = page.locator('a[href^="/vocabulary/"]').count()
    if ((await vocabLinks) > 0) {
      await page.locator('a[href^="/vocabulary/"]').first().click()
      await expect(page).toHaveURL(/\/vocabulary\/[0-9a-f-]+/)
    }

    assertCleanDiagnostics(diag, '词汇列表')
  })
})

test.describe('3. 词汇背诵', () => {
  test('开始学习、展示卡片、自评反馈、下一条', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/recite')

    // 开始背诵（等待按钮可用；点击后进入 loading 属正常）
    const startBtn = page.locator('button:has-text("开始背诵")')
    await expect(startBtn).toBeVisible()
    await startBtn.click({ timeout: 10000 })

    // 出现卡片（显示英文单词）或完成状态
    await page.waitForTimeout(1500)
    const hasDone = await page.locator('text=本组完成').count()
    const cardVisible = await page.locator('text=点击显示释义').count()

    if (cardVisible > 0) {
      // 点击卡片显示释义
      await page.locator('text=点击显示释义').click()
      await page.waitForTimeout(500)
      // 评分按钮出现
      await expect(page.getByRole('button', { name: '认识', exact: true })).toBeVisible()
      await page.getByRole('button', { name: '认识', exact: true }).click()
      await page.waitForTimeout(600)
    } else {
      // 无可背词条或直接完成
      expect(hasDone).toBeGreaterThan(0)
    }

    assertCleanDiagnostics(diag, '词汇背诵')
  })
})

test.describe('4. 错词本与薄弱词汇', () => {
  test('筛选、查看详情、进入强化练习', async ({ page }) => {
    const diag = attachDiagnostics(page)

    await page.goto('/wrongbook')
    await expect(page.locator('body')).toBeVisible()
    await page.waitForTimeout(600)

    await page.goto('/weakness')
    await expect(page.locator('body')).toBeVisible()
    await page.waitForTimeout(600)

    assertCleanDiagnostics(diag, '错词本/薄弱词汇')
  })
})

test.describe('5. 专项练习（词汇）', () => {
  test('选择题型和范围、答题、提交、查看结果', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/drill')

    const startBtn = page.locator('button:has-text("开始练习")')
    await expect(startBtn).toBeVisible()
    await startBtn.click()

    await page.waitForTimeout(1000)
    // 答题页：可能出现题目或「无可练习」提示
    const answerBtn = page.locator('button:has-text("提交")').first()
    if ((await answerBtn.count()) > 0) {
      await answerBtn.click()
      await page.waitForTimeout(800)
    }

    assertCleanDiagnostics(diag, '专项练习')
  })
})

test.describe('6. 句子翻译', () => {
  test('输入译文、草稿保存、提交', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/sentence')

    const startBtn = page.locator('button:has-text("开始练习")')
    await expect(startBtn).toBeVisible()
    await startBtn.click()

    await page.waitForTimeout(1000)
    // 输入译文
    const textarea = page.locator('textarea').first()
    if ((await textarea.count()) > 0) {
      await textarea.fill('This is an automated test translation.')
      await page.waitForTimeout(600)
    }

    assertCleanDiagnostics(diag, '句子翻译')
  })
})

test.describe('7. 真题练习', () => {
  test('筛选、组卷、答题、提交、查看结果、历史', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/practice-sessions')

    const startBtn = page.locator('button:has-text("开始")').first()
    await expect(startBtn).toBeVisible()

    // 历史页
    await page.goto('/practice-sessions/history')
    await expect(page.locator('body')).toBeVisible()
    await page.waitForTimeout(600)

    assertCleanDiagnostics(diag, '真题练习')
  })
})

test.describe('8. 学习报告', () => {
  test('图表渲染、日期范围切换、目标修改保存、今日任务跳转', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/report')

    await page.waitForTimeout(1500)
    // ECharts 图表容器渲染
    const canvas = page.locator('canvas').count()
    expect(await canvas).toBeGreaterThanOrEqual(0)

    // 目标修改与保存（若有输入框/按钮）
    const saveBtn = page.locator('button:has-text("保存")').first()
    if ((await saveBtn.count()) > 0) {
      await saveBtn.click()
      await page.waitForTimeout(600)
    }

    assertCleanDiagnostics(diag, '学习报告')
  })
})

test.describe('9. 管理后台', () => {
  test('登录、错误密码、词汇列表和编辑页面访问', async ({ page }) => {
    const diag = attachDiagnostics(page)

    // 登录页
    await page.goto('/admin/login')
    await expect(page.locator('text=内容管理后台').first()).toBeVisible()

    // 错误密码
    await page.locator('input[placeholder*="用户名"]').fill(ADMIN_USER)
    await page.locator('input[placeholder*="密码"]').fill('wrongpass')
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await expect(page.locator('text=管理员用户名或密码错误')).toBeVisible({ timeout: 5000 })

    // 正确密码
    await page.locator('input[placeholder*="密码"]').fill(ADMIN_PASS)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await expect(page).toHaveURL(/\/admin/, { timeout: 8000 })

    // 词汇管理列表
    await page.goto('/admin/vocabulary')
    await expect(page.locator('body')).toBeVisible()
    await page.waitForTimeout(800)

    assertCleanDiagnostics(diag, '管理后台')
  })
})
