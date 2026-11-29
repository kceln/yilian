# 译练 CET（YiLian CET）

面向大学英语四级（CET-4）与六级（CET-6）翻译的**翻译学习平台**。
词汇的学、背、复习是平台核心，学习主线为：重点词汇 → 单词背诵 → 词组搭配 → 单词专项练习 →
错词复习 → 翻译句子练习 → 历年真题练习 → 学习报告。

> **产品方向调整（2026-11-27，待验收）**：词汇为核心；AI 批改、AI 评分、AI 生成译文**已删除**。
> 设计与路线见 [`docs/vocabulary-design.md`](docs/vocabulary-design.md)、[`docs/roadmap.md`](docs/roadmap.md)。
> 本轮已完成安全整理：初始化 Git（排敏后首次提交）、删除 AI 批改专属代码、修订设计文档与路线。
>
> **已交付**：首页 Dashboard（当前为演示数据，待改造）、学习中心（双语文章 + 教材素材）、
> 题库与整段翻译练习（含草稿保存与练习记录）、私人材料通道 `/practice/mine`。
> **未开发**：重点词汇、单词背诵、专项练习、错词本、复习中心、学习报告、内容管理后台。

---

## 技术栈

| 层次 | 技术 |
| --- | --- |
| 前端框架 | Vue 3（Composition API + `<script setup>`） |
| 前端语言 | TypeScript |
| 构建工具 | Vite |
| UI 组件 | Element Plus（按需自动导入） |
| 样式方案 | Tailwind CSS v4 |
| 路由 | Vue Router 4 |
| 状态管理 | Pinia |
| 图表 | ECharts |
| HTTP | Axios |
| 后端框架 | FastAPI |
| ORM | SQLAlchemy 2.x |
| 数据校验 | Pydantic v2 + pydantic-settings |
| 迁移 | Alembic |
| 服务器 | Uvicorn |
| 数据库 | SQLite（开发）/ PostgreSQL（生产） |

---

## 目录结构

```
YiLian-CET/
├── frontend/                 # 前端工程
│   ├── public/
│   └── src/
│       ├── api/              # 接口层（request 实例 + modules 按业务拆分）
│       ├── assets/           # 静态资源
│       ├── components/       # 通用组件
│       ├── layouts/          # 页面布局
│       ├── router/           # 路由配置
│       ├── stores/           # Pinia 状态
│       ├── styles/           # 全局样式与设计令牌
│       ├── types/            # 类型定义
│       ├── utils/            # 工具函数
│       ├── views/            # 页面
│       ├── App.vue
│       └── main.ts
├── backend/                  # 后端工程
│   ├── alembic/              # 数据库迁移脚本
│   ├── app/
│   │   ├── api/v1/           # 接口路由与端点
│   │   ├── content/          # 初始内容（学习中心文章、教材素材、原创模拟题）
│   │   ├── core/             # 配置、日志、统一响应、分类字典
│   │   ├── db/               # 引擎、会话、连通性检测、写入校验
│   │   ├── models/           # ORM 模型
│   │   ├── schemas/          # Pydantic 数据结构
│   │   ├── services/         # 业务服务层（题库、练习等）
│   │   └── main.py           # 应用入口
│   ├── data/                 # 导入模板（真题 JSON 模板等）
│   ├── scripts/              # 数据导入脚本（seed / extract / import）
│   ├── tests/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── .env.example
├── docs/                     # 项目文档
├── scripts/                  # 启动脚本
├── .gitignore
├── docker-compose.yml        # PostgreSQL 容器（可选）
└── README.md
```

---

## 快速开始

### 1. 后端

```bash
cd backend

# 首次：创建虚拟环境并安装依赖
python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash
# .venv\Scripts\activate            # Windows CMD

pip install -r requirements-dev.txt

# 首次：复制环境变量模板
cp .env.example .env

# 启动
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- 服务地址：http://127.0.0.1:8000
- 接口文档：http://127.0.0.1:8000/docs

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

- 访问：http://127.0.0.1:5173

也可以直接双击 `scripts/` 下的启动脚本。

### 3. 生产 / 云部署

如需部署到免费云服务器（Oracle Always Free + DuckDNS + Caddy + HTTPS），
让 iPad 通过 Safari 随时访问，请阅读完整指南：

- **`deploy/DEPLOYMENT.md`** — 云部署架构、HTTPS、入口认证、备份迁移、iPad 测试、费用风险。

核心文件：`backend/Dockerfile`、`docker-compose.yml`、`deploy/Caddyfile`、`deploy/backup.sh`。

---

## 接口约定

所有接口统一返回：

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/health` | 服务健康检查（不访问数据库） |
| GET | `/api/v1/` | 项目基本信息 + 数据库连通性 |
| GET | `/api/v1/articles` | 文章分页列表，支持 `keyword` / `category` / `level` / `page` / `page_size` |
| GET | `/api/v1/articles/taxonomy` | 分类与难度的代码 + 中文名 |
| GET | `/api/v1/articles/{slug}` | 文章详情：双语逐句 + 重点标注（未发布返回 404） |
| GET | `/api/v1/practice/overview` | 题库首页统计 + 最近练习 + 推荐练习 |
| GET | `/api/v1/practice/questions` | 题目列表，支持来源 / 类型 / 年份 / 主题 / 难度 / 关键词 |
| GET | `/api/v1/practice/questions/{slug}` | 题目详情（未核验真题返回 404） |
| POST | `/api/v1/practice/attempts` | 开始练习（已有草稿则复用） |
| PUT | `/api/v1/practice/attempts/{id}` | 保存草稿 |
| POST | `/api/v1/practice/attempts/{id}/submit` | 提交练习 |
| GET | `/api/v1/practice/attempts` | 我的练习记录 |
| GET | `/api/v1/practice/attempts/{id}` | 单条记录详情 |
| GET | `/api/v1/practice/private/questions` | 私人材料列表（仅 `internal_only`，与公开题库完全隔离） |
| GET | `/api/v1/practice/private/questions/{slug}` | 私人材料详情 |

任何错误（4xx / 5xx / 参数校验失败）同样返回上述结构，`code` 为对应的 HTTP 状态码。

练习相关接口需要请求头 `X-Client-Id`：前端在浏览器本地生成并持久化的匿名标识，
用于区分「谁在练习」。**它不是登录态**，换设备或清缓存后记录不会跟随。

文章相关的数据模型、字段含义与**字符偏移约定**见 [`docs/learning-center.md`](docs/learning-center.md)；
题库的来源 / 核验 / 授权规则、匿名练习边界与**私人材料通道**见 [`docs/practice.md`](docs/practice.md)；
真题来源调查与核验档案见 [`docs/past-exam-research.md`](docs/past-exam-research.md)。
词汇核心方向的技术设计（数据模型、间隔复习算法、接口、页面）见 [`docs/vocabulary-design.md`](docs/vocabulary-design.md)；
阶段划分、验收标准与开发规则见 [`docs/roadmap.md`](docs/roadmap.md)。两份文档均为待验收状态。

`/practice/private/*` 是一条约定的例外通道：用户本人提供的第三方整理真题，
未核验、未获展示授权，因此不进公开题库、不计入任何统计，只在 `/practice/mine` 可见。
规则与隔离方式见 `docs/practice.md` 第十一节。

---

## 数据库

### 开发环境（默认）

无需安装任何数据库。`DATABASE_URL` 留空时，自动使用 `backend/yilian_cet.db`（SQLite）。

### 切换到 PostgreSQL

1. 准备一个 PostgreSQL 实例（本机安装或 `docker compose up -d`）。
2. 修改 `backend/.env`：

```env
DATABASE_URL=postgresql+psycopg://postgres:你的密码@127.0.0.1:5432/yilian_cet
```

3. 重新启动后端即可，业务代码无需任何改动。

### 数据库迁移

```bash
cd backend
alembic revision --autogenerate -m "描述本次变更"
alembic upgrade head
```

每次改动模型后，用 `alembic check` 验证「模型与迁移脚本无差异」，避免漏写迁移：

```bash
cd backend
.venv/Scripts/python.exe -m alembic check
```

### 数据库备份与恢复

开发环境使用 SQLite 单文件（`backend/yilian_cet.db`）。项目提供了带**完整性校验**的备份/恢复脚本，
跨平台通用（Windows / Linux），备份**不覆盖原库、不覆盖已有备份**，恢复前**自动备份当前库**：

```bash
# 备份（含 PRAGMA integrity_check 校验，按时间戳命名到 backend/backups/）
python scripts/backup-db.py --db backend/yilian_cet.db --out backend/backups

# 恢复（恢复前自动备份当前库为 yilian_cet.db.pre-restore-<时间戳>）
python scripts/restore-db.py --from backend/backups/yilian_cet.db.bak-20261201-120000 --to backend/yilian_cet.db
```

Windows 用户也可直接双击 `scripts/backup-local.bat` 一键备份。

> `.db`、`.db.bak*`、`backend/backups/`、`.dump` 均已在 `.gitignore` 中忽略，不会误提交到仓库。

切换到 PostgreSQL 后，用官方工具备份/恢复：

```bash
# 备份
pg_dump -U postgres -Fc yilian_cet > yilian_cet_$(date +%Y%m%d).dump

# 恢复（先确保目标库已存在且为空）
pg_restore -U postgres -d yilian_cet --clean --if-exists yilian_cet_20260101.dump
```

### 导入学习中心初始内容

示例文章**不会**在服务启动时自动写入，需要显式执行 seed 脚本：

```bash
cd backend
.venv/Scripts/python.exe -m scripts.seed_articles          # 幂等导入，已存在的跳过
.venv/Scripts/python.exe -m scripts.seed_articles --force  # 删除同 slug 内容后重建
```

脚本以 `slug` 为唯一键，重复执行不会产生重复数据。

### 导入教材配套素材（《中国文化概况》）

教材正文与逐句标注已按「方案 B」迁移到本地私有数据目录 `backend/data/textbook/`（该目录
已加入 `.gitignore`，不进版本库），由 `app/content/textbook.py` 加载器动态读取。用独立脚本导入，
不会与原创素材混在一起：

```bash
cd backend
.venv/Scripts/python.exe -m scripts.import_textbook          # 幂等导入
.venv/Scripts/python.exe -m scripts.import_textbook --force  # 正文修订后重建
```

教材素材的 `source_type` 为 `textbook`，页面上显示为「教材配套素材」并附版权声明，
**不会被标记成历年真题**。教材已获公开授权；教材是扫描件、正文按页转录，所以按章节分批扩充。

已覆盖：Overview 2 篇、第 7 章传统节日 4 篇、第 8 章饮食文化 10 篇（共 16 篇 / 166 组中英对照 / 365 处标注）。
扫描页转结构化对照的工具有 `scripts/extract_textbook.py`，用法见 `docs/learning-center.md`。

### 导入题库内容

```bash
cd backend
.venv/Scripts/python.exe -m scripts.seed_practice            # 12 道平台原创模拟题（幂等）
.venv/Scripts/python.exe -m scripts.seed_practice --force    # 重建（会删除其练习记录）

# 真题 / 教材练习走 JSON 批量导入，先试运行再正式导入
.venv/Scripts/python.exe -m scripts.import_questions --file data/past_exam_import_template.json --dry-run
.venv/Scripts/python.exe -m scripts.import_questions --file my_questions.json

# 私人材料：只进 internal_only 通道，脚本拒绝标成已核验或已发布
.venv/Scripts/python.exe -m scripts.import_private_questions --file data/private/private_exam_materials.json --dry-run
.venv/Scripts/python.exe -m scripts.import_private_questions --file data/private/private_exam_materials.json
```

**题库里目前没有历年真题**：本项目没有可靠且已获授权的真题原文，
按「宁缺勿假」原则不预置任何真题数据。真题必须提供年份、批次、来源与核验依据，
且授权状态允许，才会出现在列表里；待核验记录不会公开。
规则与字段说明见 `docs/practice.md`。

---

## 环境变量

全部位于 `backend/.env`（由 `.env.example` 复制而来，已被 git 忽略）。

| 变量 | 说明 | 默认值 |
| --- | --- | --- |
| `DATABASE_URL` | 数据库连接串，留空用 SQLite | 空 |
| `CORS_ORIGINS` | 允许的前端来源，逗号分隔 | `http://localhost:5173,...` |
| `LOG_LEVEL` | 日志级别 | `INFO` |
| `ENVIRONMENT` | 运行环境（development/production） | `development` |
| `DEBUG` | 调试开关 | `true` |
| `HOST` / `PORT` | 服务监听地址与端口 | `127.0.0.1` / `8000` |
| `ADMIN_USERNAME` | 管理后台初始账号 | `admin` |
| `ADMIN_PASSWORD` | 管理后台初始密码（留空则不创建、不可登录） | 空 |

**安全底线**：真实密码、API Key 一律只存在于 `backend/.env`，不进入代码、不进入前端打包产物、不提交到仓库。

---

## 常用命令

### 前端

| 命令 | 说明 |
| --- | --- |
| `npm run dev` | 启动开发服务器 |
| `npm run build` | 类型检查 + 生产构建 |
| `npm run preview` | 预览构建产物 |
| `npm run lint` | ESLint 检查 |
| `npm run format` | Prettier 格式化 |
| `npm run type-check` | 仅做类型检查 |

### 后端

| 命令 | 说明 |
| --- | --- |
| `uvicorn app.main:app --reload` | 启动开发服务器 |
| `pytest` | 运行测试 |
| `alembic upgrade head` | 执行迁移 |

---

## 日志与异常处理

- 后端日志统一通过 `app/core/logging.py` 的 `setup_logging()` 初始化，级别由 `LOG_LEVEL` 环境变量控制（默认 `INFO`）。
- 所有 HTTP 异常、参数校验失败、未捕获异常都走 `app/main.py` 里的全局异常处理器，统一返回 `{code, message, data}` 结构：
  - 4xx/5xx 返回对应的 `code` 与可读的 `message`；
  - 未捕获异常只返回「服务器内部错误」，**不向前端泄露堆栈、文件路径或密钥**；
  - 数据库连接串在日志中会经 `mask_database_url()` 脱敏，密码不会打印。
- 生产环境建议把 `ENVIRONMENT=production`、`DEBUG=false`，并关闭 `/docs` 与 `/redoc`（在 `app/main.py` 中按环境切换）。

## 私有数据目录与保护

以下目录/文件包含受版权保护或未获公开授权的材料，**已加入 `.gitignore`，不进版本库**：

| 路径 | 内容 | 保护原因 |
| --- | --- | --- |
| `backend/data/private/` | 用户提供的第三方整理真题原文 | 未核验、未获公开展示授权，仅 `internal_only` 通道个人使用 |
| `backend/data/textbook/` | 《中国文化概况》教材正文与逐句标注 | 受版权保护的转录内容 |
| `backend/.env` | 数据库密码、管理后台密码等 | 密钥不得入版本库（模板见 `.env.example`） |

公开推送前请确认这些目录未被追踪（`git ls-files backend/data/` 应为空）。任何真实密码、API Key
只存在于本地 `.env`，不进入代码、前端打包产物或 Git 仓库。

---

## 开发规范

1. 前后端完全分离，通过 `/api/v1` 通信。
2. 接口按业务域拆分到 `api/v1/endpoints/`，统一在 `router.py` 挂载。
3. 前端接口调用统一走 `api/modules/`，组件内不拼接 URL。
4. 配置与代码分离，所有可变项走环境变量。
5. 不引入未经评估的依赖。
