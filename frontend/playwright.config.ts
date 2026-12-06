import { defineConfig } from '@playwright/test'

/**
 * Playwright 浏览器实测配置（纯前端版）。
 * 使用本机已安装的 Microsoft Edge（channel: 'msedge'），无需下载 chromium。
 * 基址指向发布目录 github-pages-site 的静态服务器（8899）。
 * 启动方式：cd github-pages-site && python -m http.server 8899 --bind 127.0.0.1
 *
 * 纯前端版无后端，所有数据存 localStorage，测试直接覆盖真实产物。
 */
export default defineConfig({
  testDir: './e2e',
  timeout: 60_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [['list']],
  use: {
    baseURL: 'http://127.0.0.1:8899',
    headless: true,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    // 记录控制台错误与网络失败，供断言使用
    launchOptions: {},
  },
  projects: [
    {
      name: 'desktop',
      use: { browserName: 'chromium', channel: 'msedge', viewport: { width: 1440, height: 900 } },
    },
    {
      name: 'tablet',
      use: { browserName: 'chromium', channel: 'msedge', viewport: { width: 768, height: 1024 } },
    },
    {
      name: 'mobile',
      use: {
        browserName: 'chromium',
        channel: 'msedge',
        viewport: { width: 390, height: 844 },
        // 移动端 UA，模拟手机浏览器行为（响应式/断点判断）
        userAgent:
          'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
        isMobile: true,
        hasTouch: true,
      },
    },
    // iPad Safari 适配：用 WebKit 内核（Safari 同源）+ iPad 视口模拟。
    // 注意：这是「模拟」，不是真实 iPad 实测；真实 iPad 需按交付说明手动验证。
    {
      name: 'ipad-safari',
      use: {
        browserName: 'webkit',
        // iPad 竖屏逻辑分辨率（CSS 像素）
        viewport: { width: 768, height: 1024 },
        userAgent:
          'Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
        isMobile: true,
        hasTouch: true,
        deviceScaleFactor: 2,
      },
    },
  ],
})
