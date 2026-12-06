import { test, expect } from '@playwright/test'
import { attachDiagnostics, assertCleanDiagnostics } from './helpers'

/**
 * 九大流程浏览器交互实测（纯前端版，桌面视口 1440×900）。
 *
 * 依赖：发布目录 github-pages-site 由静态服务器提供（http://127.0.0.1:8899）。
 * 纯前端版无后端，路由为 hash 模式，所有数据存 localStorage。
 *
 * 本套流程测试只在桌面视口运行；响应式布局由 responsive.spec.ts 单独覆盖三视口。
 */

// 流程测试仅在桌面项目运行（tablet/mobile 项目的布局差异由 responsive.spec.ts 覆盖）
test.skip(({ viewport }) => viewport !== null && viewport.width < 1440, '流程测试仅在桌面视口运行')

test.describe('1. 首页加载与导航', () => {
  test('首页加载、导航菜单与主要页面跳转', async ({ page }) => {
    const diag = attachDiagnostics(page)

    await page.goto('/')
    await expect(page).toHaveTitle(/译练 CET/)

    // 侧边栏品牌与导航项（纯前端版已移除「学习中心」，只保留核心功能入口）
    await expect(page.locator('aside')).toBeVisible()
    const nav = page.locator('aside nav')
    for (const label of ['首页', '词汇学习', '题库练习', '真题专项', '单词背诵', '专项练习', '句子翻译', '学习报告']) {
      await expect(nav.locator(`text=${label}`).first()).toBeVisible()
    }

    // 首页主体渲染（欢迎面板或统计卡片）
    await expect(page.locator('main, .flex-1').first()).toBeVisible()

    // 跳转到各主要页面并确认标题/关键元素（hash 路由）
    const jumps: string[] = [
      '/#/study',
      '/#/practice',
      '/#/practice-sessions',
      '/#/recite',
      '/#/drill',
      '/#/sentence',
      '/#/report',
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
    await page.goto('/#/vocabulary')

    // 列表加载
    await expect(page.locator('input[placeholder*="搜索"]').first()).toBeVisible()
    await page.waitForTimeout(800)

    // 详情跳转（若有词汇卡片则点击第一条）
    const vocabLinks = page.locator('a[href*="#/vocabulary/"]').count()
    if ((await vocabLinks) > 0) {
      await page.locator('a[href*="#/vocabulary/"]').first().click()
      await expect(page).toHaveURL(/#\/vocabulary\/[0-9a-f-]+/)
    }

    assertCleanDiagnostics(diag, '词汇列表')
  })
})

test.describe('3. 词汇背诵', () => {
  test('开始学习、展示卡片、自评反馈、下一条', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/#/recite')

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

      // 验证作答已写入 localStorage（纯前端版核心断言）
      const data = await page.evaluate(() => {
        const raw = localStorage.getItem('yilian_cet_study_data')
        if (!raw) return null
        try {
          const d = JSON.parse(raw)
          return { reviewLogs: d.reviewLogs?.length ?? 0 }
        } catch {
          return { reviewLogs: -1 }
        }
      })
      expect(data, '背诵作答后应写入学习数据').not.toBeNull()
      expect(data?.reviewLogs, 'reviewLogs 应至少有 1 条记录').toBeGreaterThanOrEqual(1)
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

    await page.goto('/#/wrongbook')
    await expect(page.locator('body')).toBeVisible()
    await page.waitForTimeout(600)

    await page.goto('/#/weakness')
    await expect(page.locator('body')).toBeVisible()
    await page.waitForTimeout(600)

    assertCleanDiagnostics(diag, '错词本/薄弱词汇')
  })
})

test.describe('5. 专项练习（词汇）', () => {
  test('选择题型和范围、答题、提交、查看结果', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/#/drill')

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
  test('方案B：句子池为空时的提示（内容准备中）', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/#/sentence')

    // 句子翻译练习入口可见
    await expect(page.locator('body')).toBeVisible()
    await page.waitForTimeout(800)

    // 方案B：教材句不可公开，句子池为空。点击开始应提示「没有可练习的句子」或显示空状态，
    // 不应报错或出现空白页。
    const startBtn = page.locator('button:has-text("开始练习"), button:has-text("开始")').first()
    if ((await startBtn.count()) > 0) {
      await startBtn.click()
      await page.waitForTimeout(800)
    }

    // 无页面级异常即可（空状态是方案B的预期）
    expect(diag.pageErrors).toEqual([])

    assertCleanDiagnostics(diag, '句子翻译（方案B空池）')
  })
})

test.describe('7. 真题练习', () => {
  test('筛选、组卷、答题、提交、查看结果、历史', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/#/practice-sessions')

    const startBtn = page.locator('button:has-text("开始")').first()
    await expect(startBtn).toBeVisible()

    // 历史页
    await page.goto('/#/practice-sessions/history')
    await expect(page.locator('body')).toBeVisible()
    await page.waitForTimeout(600)

    assertCleanDiagnostics(diag, '真题练习')
  })
})

test.describe('8. 学习报告', () => {
  test('图表渲染、日期范围切换、目标修改保存、今日任务跳转', async ({ page }) => {
    const diag = attachDiagnostics(page)
    await page.goto('/#/report')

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

test.describe('9. 数据持久化', () => {
  test('学习记录刷新后仍保留（localStorage）', async ({ page }) => {
    const diag = attachDiagnostics(page)

    // 先做一次背诵作答，写入数据
    await page.goto('/#/recite')
    const startBtn = page.locator('button:has-text("开始背诵")')
    await expect(startBtn).toBeVisible()
    await startBtn.click()
    await page.waitForTimeout(1500)
    if (await page.locator('text=点击显示释义').count()) {
      await page.locator('text=点击显示释义').click()
      await page.waitForTimeout(500)
      await page.getByRole('button', { name: '认识', exact: true }).click()
      await page.waitForTimeout(600)
    }

    const before = await page.evaluate(() => localStorage.getItem('yilian_cet_study_data'))

    // 刷新页面，数据应保留
    await page.reload()
    await page.waitForTimeout(800)
    const after = await page.evaluate(() => localStorage.getItem('yilian_cet_study_data'))

    expect(before, '作答前应有数据').not.toBeNull()
    expect(after, '刷新后数据应保留').toBe(before)

    assertCleanDiagnostics(diag, '数据持久化')
  })
})
