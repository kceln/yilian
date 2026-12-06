import { fileURLToPath, URL } from 'node:url'

import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import { ElementPlusResolver } from 'unplugin-vue-components/resolvers'
import { defineConfig } from 'vite'

/**
 * 后端地址可由环境变量覆盖。
 * 默认 8000；联调 AI 批改的 mock 实例（另起端口）时，
 * 用 VITE_PROXY_TARGET=http://127.0.0.1:8001 启动即可，不必改代码。
 */
const apiTarget = process.env.VITE_PROXY_TARGET ?? 'http://127.0.0.1:8000'

export default defineConfig({
  // 纯前端 GitHub Pages 部署：资源用相对路径，无论部署在哪个子路径都能正确加载。
  // hash 路由下路由本身不依赖 base，只有静态资源（JS/CSS/图标）需要相对路径。
  base: './',
  plugins: [
    vue(),
    // Tailwind CSS v4：走官方 Vite 插件，不再需要 postcss 配置与 tailwind.config.js
    tailwindcss(),
    // Element Plus 按需自动导入：ElMessage 等函数式 API 及其样式
    AutoImport({
      resolvers: [ElementPlusResolver()],
      dts: 'src/types/auto-imports.d.ts',
    }),
    // Element Plus 组件按需注册，模板中无需手动 import
    Components({
      resolvers: [ElementPlusResolver()],
      dts: 'src/types/components.d.ts',
    }),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  optimizeDeps: {
    /**
     * Element Plus 的组件与样式由 unplugin 按需注入，只有用到该组件的路由
     * 首次被访问时才会被发现。这里显式列出项目实际使用的组件样式，
     * 让它们全部进入首轮预构建，避免开发过程中因「发现新依赖」而触发
     * 二次全量预构建（那会导致整页强制刷新）。
     */
    include: [
      'element-plus/es',
      'element-plus/es/components/base/style/css',
      ...[
        'alert',
        'button',
        'card',
        'config-provider',
        'descriptions',
        'descriptions-item',
        'drawer',
        'icon',
        'input',
        'link',
        'pagination',
        'popover',
        'tag',
        'tooltip',
      ].map((name) => `element-plus/es/components/${name}/style/css`),
    ],
  },
  server: {
    host: '127.0.0.1',
    port: 5173,
    // 开发环境把 /api 代理到后端，前端统一用相对路径请求，天然规避跨域
    proxy: {
      '/api': {
        target: apiTarget,
        changeOrigin: true,
      },
    },
  },
  // 本地预览生产构建产物时同样需要代理，否则联调会 404
  preview: {
    host: '127.0.0.1',
    port: 4173,
    proxy: {
      '/api': {
        target: apiTarget,
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    chunkSizeWarningLimit: 1200,
    rollupOptions: {
      output: {
        // ECharts 体积较大且更新频率低，单独成块以便长期缓存
        manualChunks(id: string) {
          if (id.includes('node_modules/echarts')) return 'echarts'
          if (id.includes('node_modules/zrender')) return 'echarts'
          return undefined
        },
      },
    },
  },
})
