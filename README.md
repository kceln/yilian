# 译练 CET · 纯前端发布版

这是「译练 CET」四六级翻译学习平台的**纯前端版本**，可直接部署到 GitHub Pages，无需后端、无需数据库、无需云服务器。

## 目录内容

```
github-pages-site/
├── index.html          # 入口页（hash 路由，资源相对路径）
├── favicon.svg         # 站点图标
├── icons.svg           # 图标雪碧图
└── assets/             # 构建产物（JS / CSS，含打包的静态词汇与题库数据）
```

## 技术说明

- **架构**：Vue 3 + TypeScript + Vite 纯前端，所有学习数据存浏览器 `localStorage`（`yilian_cet_` 前缀）。
- **路由**：hash 模式（`/#/vocabulary` 等），GitHub Pages 刷新子页面不会 404。
- **资源路径**：相对路径（`./assets/...`），部署到任意子路径都能正确加载。
- **无后端依赖**：背诵、专项练习、句子翻译、真题练习、学习报告等核心功能全部在浏览器本地完成。

## 部署到 GitHub Pages

### 方式一：手动上传

1. 在 GitHub 新建一个**公开仓库**（如 `yilian-cet`）。
2. 把本目录（`github-pages-site/`）里的所有文件上传到仓库根目录（或 `docs/` 目录）。
3. 进入仓库 **Settings → Pages**，把 Source 设为：
   - 若文件在根目录 → 选 `main` 分支、`/ (root)`；
   - 若文件在 `docs/` → 选 `main` 分支、`/docs`。
4. 保存后稍等 1–2 分钟，访问 `https://<你的用户名>.github.io/<仓库名>/` 即可。

### 方式二：命令行推送

```bash
cd github-pages-site
git init
git add .
git commit -m "发布纯前端版"
git branch -M main
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git push -u origin main
# 再到 Settings → Pages 启用 GitHub Pages
```

> 注意：这个独立目录**不包含**原项目 Git 历史（初始提交里含有教材正文转录，不宜随代码公开传播）。请用全新的仓库或全新的 `main` 分支发布，不要合并回原项目的 Git 历史。

## 已包含的功能

| 功能 | 说明 |
|---|---|
| 词汇学习 | 451 条词汇，分类浏览、详情、掌握状态 |
| 单词背诵 | 间隔复习算法（0/1/3/7/15/30 天），熟悉/模糊/不认识 |
| 专项练习 | 五种题型，AI 判分逻辑本地化 |
| 句子翻译 | 翻译练习与对照 |
| 真题专项 | 12 道平台原创模拟题 |
| 单题自由练习 | 题库逐题练习，草稿自动保存 |
| 学习报告 | 学习统计、薄弱词汇、目标进度 |

## 已移除的内容

- 管理后台（admin）：本地内容管理功能，纯前端版不需要。
- 文章阅读（学习中心）：原教材正文转录因版权风险不公开。
- 33 道个人真题材料（internal_only）：未获公开授权，不导出、不发布。
- 后端服务（FastAPI + Docker）：全部由 localStorage 替代。

## 数据说明

- 所有学习记录仅保存在你自己的浏览器 `localStorage`，不会上传到任何服务器。
- 换浏览器或清除浏览器数据会丢失学习记录，可通过「设置」里的备份/恢复功能导出导入。
- 无账号体系，无需登录。
