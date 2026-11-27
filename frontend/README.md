# 前端工程说明

本项目为「译练 CET」前端，技术栈与整体说明见仓库根目录 [README.md](../README.md)。

- 开发启动：`npm run dev`（http://127.0.0.1:5173）
- 类型检查：`npm run type-check`
- 代码检查：`npm run lint`
- 生产构建：`npm run build`

开发环境下 `/api` 请求由 Vite 代理转发到 `http://127.0.0.1:8000`，见 `vite.config.ts`。
