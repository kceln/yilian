# 译练 CET — 免费云服务器部署指南

> 目标：免费云服务器 + 免费 DuckDNS 子域名 + HTTPS，让 iPad 通过 Safari 随时访问，电脑关机也不影响。
> 预算：不购买服务器、不购买域名、不升级付费套餐、不产生订阅费用。

> ⚠️ 本指南是「准备与说明」，**不包含任何真实密钥**。云账号注册、身份验证、DuckDNS 申请、
> 付款信息验证等均需你（或监护人）自行完成。本阶段不替你注册账号、不创建云资源、不上传私人数据。

---

## 一、推荐的免费云服务器架构

```
                  ┌─────────────────────────────────────────┐
   iPad Safari     │  Oracle Cloud Always Free VM            │
  ──── HTTPS ────▶ │                                        │
   (家庭/外出)      │   ┌─────────┐   ┌──────────────────┐  │
                   │   │  Caddy  │──▶│  app 容器          │  │
   yilian-study    │   │ :80/:443│   │  FastAPI          │  │
   .duckdns.org    │   │ 反代+HTTPS│   │  (托管 Vue dist) │  │
                   │   │ Basic Auth│   │  SQLite → /data  │  │
                   │   └─────────┘   └────────┬─────────┘  │
                   │                         appdata 卷    │
                   │                    (持久化，不随容器丢) │
                   └─────────────────────────────────────────┘
```

- **Caddy**：反向代理 + 自动 HTTPS（Let's Encrypt）+ 入口 Basic Auth，只暴露 80/443。
- **app**：FastAPI 后端，同源托管 Vue 前端 `dist`，SQLite 数据持久化到命名卷 `appdata`。
- **后端不暴露公网端口**：仅 Caddy 对外，`8000` 只在容器内部网络可达。

### 为什么选这套
- **免费**：Oracle Always Free + DuckDNS + Let's Encrypt 均 0 元。
- **简单**：一个 `docker compose up -d` 即可起全部服务。
- **安全**：Caddy 在入口挡一层 Basic Auth，后端端口不对外，生产环境关闭 API 文档。
- **稳定**：`restart: unless-stopped` + 健康检查 + SQLite 持久化卷。

---

## 二、云服务器资源规格与兼容性

### Oracle Cloud Always Free 资源（以官网当前说明为准）

| 项目 | Always Free 规格 | 本项目需求 | 是否满足 |
|---|---|---|---|
| 计算 | 2× Ampere A1（ARM64）+ 1GB 内存 / 节点 | FastAPI 单 worker + Caddy，内存 < 512MB | ✅ 充足 |
| 或 | 2× AMD64 VM（1/8 OCPU, 1GB 内存）| 同上 | ✅ 充足 |
| 存储 | 总计 200GB 块存储 | SQLite + 镜像约 1GB | ✅ 充足 |
| 出站流量 | 每月 10TB | 个人学习，极低 | ✅ 充足 |

### 架构兼容性结论

| 检查项 | 结果 |
|---|---|
| ARM64 / AMD64 兼容 | ✅ 镜像用多架构基础镜像（node:22-alpine、python:3.13-slim、caddy:2-alpine），两种架构都能构建 |
| Python 依赖 | ✅ 全部为纯 Python/带预编译 wheel 的包（fastapi、sqlalchemy、alembic、psycopg[binary]、aiofiles），ARM64 有 wheel |
| 前端构建 | ✅ node:22-alpine 多架构 |
| SQLite 持久化 | ✅ 挂载到命名卷 `appdata`，不落容器临时层 |
| 内存 | ✅ 单 worker uvicorn + Caddy 约 200-300MB，1GB 内存够用 |
| 磁盘 | ✅ 镜像 + 数据库 < 500MB |

### ⚠️ 风险提示（务必阅读）
1. **免费资源资格**：Oracle 免费资源有容量、区域、资格限制，注册需手机+银行卡验证（未成年人需监护人协助）。
   **官方说明：未主动升级付费账户不会扣费**，但不要为了注册而升级付费计划。
2. **不能保证永久免费**：云厂商可能调整免费政策。建议定期本地备份数据库（见第六节）。
3. **Arm A1 实例可能缺货**：某些区域 Ampere 实例长期「out of capacity」，可能需要改用 AMD64 免费实例，或等资源释放。

---

## 三、部署文件与修改清单

| 文件 | 作用 |
|---|---|
| `backend/Dockerfile` | 多阶段构建：前端 dist + 后端运行时，非 root 运行 |
| `docker-compose.yml` | 编排 app + caddy + 持久化卷 |
| `deploy/Caddyfile` | 反代 + 自动 HTTPS + 入口 Basic Auth |
| `deploy/backup.sh` | 云端定时备份脚本 |
| `deploy/DEPLOYMENT.md` | 本文档 |
| `.dockerignore` | 构建时排除私有材料/数据库/密钥/.git |
| `.env.example` | 生产环境变量模板（域名/邮箱/密码哈希） |
| `scripts/backup-db.py` / `restore-db.py` | 跨平台备份/恢复脚本 |
| `backend/app/main.py` | 同源托管前端 dist + SPA 回退 + 生产关闭文档 |
| `backend/app/core/config.py` | HOST 默认 0.0.0.0、STATIC_DIR 配置 |

---

## 四、DuckDNS 免费域名配置说明

1. 到 [duckdns.org](https://www.duckdns.org) 用 GitHub/Google 账号登录。
2. 申请一个子域名，如 `yilian-study.duckdns.org`。
3. 记录你的 **Token**（一串字符串，用于动态 DNS 更新）。

> ⚠️ **Token 是敏感凭据，等同密码**。本方案默认 Oracle 云服务器有固定公网 IP，
> 因此**首次只需在 DuckDNS 后台把域名指向服务器公网 IP 即可，不需要在服务器上跑 DDNS 更新脚本**，
> 也就无需把 Token 存到服务器。若你的公网 IP 会变，才需要额外配置 DDNS（见下文）。

### 公网 IP 固定时（推荐）
直接在 DuckDNS 后台「current ip」填服务器的公网 IP 即可，无需 Token 落盘。

### 公网 IP 会变时（可选 DDNS）
若 IP 会变动，才需要定时更新。此时 Token 通过**环境变量**传入，**不写入代码或 Git**：

```bash
# 在云服务器上用 crontab 定时更新（Token 放环境变量，勿写进脚本明文）
0 */6 * * * curl -s "https://www.duckdns.org/update?domains=yilian-study&token=${DUCKDNS_TOKEN}&ip=" >> /dev/null
```

---

## 五、HTTPS 配置说明（Let's Encrypt + Caddy）

Caddy 会**自动**申请并续期证书，无需手动操作：

1. 域名（`SITE_DOMAIN`）必须已解析到服务器公网 IP。
2. 服务器 80/443 端口可被公网访问（Oracle 默认安全组需放行 80/443，见第十节）。
3. `ACME_EMAIL` 填写你的邮箱（用于证书到期提醒）。
4. 启动后 Caddy 自动向 Let's Encrypt 申请证书，并每 90 天自动续期。

证书与续期状态持久化在 `caddy_data` 卷，容器重建不丢失。

**HTTP 自动跳转 HTTPS**：Caddy 默认对配置了 TLS 的站点把 HTTP 请求 301 到 HTTPS。

---

## 六、私人访问认证方案（重要）

当前项目用 `X-Client-Id` 做**匿名学习记录隔离**，它**不是身份认证**：

| | X-Client-Id | 入口 Basic Auth（Caddy） | 管理后台认证 |
|---|---|---|---|
| 层级 | 应用内匿名标识 | 站点入口访问控制 | 后台管理员登录 |
| 作用 | 区分「谁在练习」 | 挡住未授权访客进入网站 | 保护内容管理后台 |
| 凭据 | 浏览器随机生成，非秘密 | 用户名+密码 | 用户名+密码 |
| 能防住 | —（换浏览器=新用户）| 陌生人访问整站 | 非管理员改内容 |
| 换设备 | 记录不跟随 | 需重新输入密码 | 需重新登录 |

**因此，允许公网访问前，必须在 Caddy 层加 Basic Auth**，这是本方案的入口保护：

- 前端页面和所有 API 请求都经过 Caddy 的 Basic Auth；
- 未认证访问统一返回 401，不进入后端；
- 密码用 **bcrypt 哈希**（不是明文）保存在 Caddy 配置；
- 认证信息只在 HTTPS 加密通道传输；
- 管理后台的 HTTP Basic 认证继续保留，与入口 Basic Auth 是**两层独立认证**，请设置不同密码。

### 生成 Basic Auth 密码哈希
```bash
# 在任意装有 docker 的机器上：
docker run --rm caddy:2-alpine caddy hash-password --plaintext '你的强密码'
# 输出形如 $2a$14$...，把整串填进 .env 的 BASIC_AUTH_HASH
```

### Basic Auth 与应用账户系统的区别（说明）
- **Basic Auth 是「站点门禁」**：一个用户名+密码，验证通过即可看全站，没有用户体系、没有权限细分、没有找回密码。
- **真正的账户系统**（本阶段未实现）：每人独立账号、可区分进度、可重置密码、可封禁。个人自用场景，入口 Basic Auth 已足够；若未来要多人共用，才需要引入账号系统。

---

## 七、数据库备份、恢复与迁移

### 7.1 本地备份（Windows）
```bat
:: 双击 scripts/backup-local.bat
:: 或手动：
backend\.venv\Scripts\python.exe scripts\backup-db.py --db backend\yilian_cet.db --out backend\backups
```
备份文件按时间戳命名，**不覆盖原库、不覆盖已有备份**。

### 7.2 本地恢复（恢复前自动备份当前库）
```bat
backend\.venv\Scripts\python.exe scripts\restore-db.py --from backend\backups\yilian_cet.db.bak-20261201-120000 --to backend\yilian_cet.db
```
脚本会先自动备份当前库到 `backend/backups/yilian_cet.db.pre-restore-<时间戳>`，再做恢复。

### 7.3 云端定时备份
把 `deploy/backup.sh` 放到云服务器，配 crontab 每天凌晨备份（详见脚本注释）。备份前做完整性校验，保留最近 14 份。

### 7.4 从 Windows 迁移数据库到云端（重要）
> ⚠️ **不要**直接把本地正式库 `scp` 上传后覆盖云端——那会把你的个人真题、私有材料的学习记录一起带上。
> 请按下面步骤，**只迁移你确认要保留的学习数据**：

1. **先备份**：本地跑一次 `backup-db.py`。
2. **决定迁移范围**：确认要带走哪些学习记录（词汇掌握、练习记录等），
   以及是否要带走 33 道 `internal_only` 真题的作答记录。
3. **用独立测试库验证**：把备份复制到云端 `/opt/yilian-cet/`，先用测试库做一次恢复演练，
   确认 `PRAGMA integrity_check` 通过、数据可读。
4. **正式恢复**：停云端 app 容器 → 用 `restore-db.py` 恢复 → 重启容器。
5. **注意**：云端恢复脚本同样会先自动备份云端当前库，不会覆盖丢失。

> 本阶段**不替你上传任何数据库、真题材料或私人数据**。迁移操作由你自行决定和执行。

---

## 八、iPad Safari 测试结果

### 模拟测试（本阶段已完成）
用 Playwright **WebKit 内核**（Safari 同源）+ iPad 视口 + iPad UA 模拟，**这是模拟，不是真机实测**。

| 检查项 | 结果 |
|---|---|
| 首页加载与导航（横竖屏） | ✅ 通过，无横向溢出 |
| 词汇列表/搜索/卡片 | ✅ 通过 |
| 单词背诵卡片与自评点击区域（≥32px）| ✅ 通过 |
| 错词本与薄弱词汇 | ✅ 通过，可滚动 |
| 专项练习答题区 | ✅ 通过 |
| 句子翻译输入框（软键盘不溢出）| ✅ 通过 |
| 真题练习组卷入口 | ✅ 通过 |
| 学习报告图表/空状态 | ✅ 通过 |
| 刷新后本地学习记录恢复 | ✅ 通过 |

共 9 项，全部通过。

### 真实 iPad 手动测试步骤（需你自行完成）
1. iPad 与云服务器能访问公网。
2. Safari 打开 `https://你的域名.duckdns.org`。
3. 输入入口 Basic Auth 的用户名密码。
4. 依次点开：首页 → 词汇学习 → 单词背诵（横屏+竖屏各测一遍）→ 专项练习 → 句子翻译 → 真题练习 → 学习报告。
5. 重点观察：弹窗是否居中、图表是否清晰、软键盘弹出后输入框是否被遮挡、横竖屏切换是否错位。
6. **添加到主屏幕**：Safari 分享按钮 → 「添加到主屏幕」，会生成 App 图标，点开即全屏访问（若想获得更好的 PWA 体验，需后续阶段补充 manifest 与图标，本阶段未做）。
7. 记录任何与模拟结果不一致的问题，反馈回来修复。

---

## 九、全量测试结果

| 测试项 | 结果 |
|---|---|
| 后端全量 pytest | ✅ 263 passed |
| alembic check | ✅ 无新迁移差异 |
| 前端 vue-tsc | ✅ 通过 |
| 前端 ESLint | ✅ 0 错误 0 警告 |
| Vite production build | ✅ 2454 模块 |
| 后端同源托管（SPA 回退/静态/API）| ✅ 通过 |
| 生产安全边界（docs 关闭/401/静态不泄露）| ✅ 通过 |
| 备份/恢复脚本 | ✅ 通过（完整性校验+自动备份）|
| iPad Safari 模拟测试 | ✅ 9 passed |

**未能在本机验证**（需在云服务器执行）：
- ❌ Docker 镜像构建（本机无 Docker）
- ❌ 容器启动 / `docker compose up`
- ❌ Caddy 自动 HTTPS 实际签发
- ❌ SQLite 持久化卷跨容器重启验证
- ❌ 入口 Basic Auth 实际拦截验证

---

## 十、实际云端部署需要你（或监护人）完成的步骤

1. **注册 Oracle Cloud**（需手机+银行卡验证，未成年人由监护人协助；不要升级付费）。
2. **创建 Always Free VM**：任选 ARM64（Ampere A1）或 AMD64，Ubuntu 22.04/24.04，≥1GB 内存。
3. **放行端口**：在 Oracle 控制台「虚拟云网络 → 安全列表」放行 **80 和 443**（HTTP/HTTPS），**不要放行 8000**。
4. **安装 Docker**：`curl -fsSL https://get.docker.com | sh`，并安装 `docker compose`。
5. **申请 DuckDNS 子域名**，把域名解析到服务器公网 IP。
6. **生成 Basic Auth 密码哈希**（见第六节）。
7. **准备 `.env`**：复制 `.env.example`，填 `SITE_DOMAIN`、`ACME_EMAIL`、`BASIC_AUTH_HASH`、`ADMIN_PASSWORD`。
8. **上传部署包**（只含审计过的代码，**不含** .git、.env、数据库、私有材料——见 `.dockerignore`）。
9. **启动**：`docker compose up -d --build`。
10. **验证**：浏览器打开 `https://域名`，确认 HTTPS 生效、Basic Auth 拦截、各页面正常。
11. **配 crontab 定时备份**（`deploy/backup.sh`）。

---

## 十一、可能产生费用的环节及避免误升级

| 环节 | 风险 | 避免方法 |
|---|---|---|
| Oracle 账号 | 误升级付费计划才收费 | 注册时选 Always Free，**不要点「升级账户」** |
| 块存储 | 免费额度 200GB，超出才收费 | 本项目 < 1GB，远低于额度 |
| 出站流量 | 免费 10TB/月，超出才收费 | 个人学习几乎不产生流量 |
| 公网 IP | Always Free 含一个免费保留 IP | 不要额外申请/更换收费 IP |
| DuckDNS | 完全免费 | — |
| Let's Encrypt | 完全免费 | — |

**核心原则**：只用 Always Free 额度，出现任何「升级」「付费」「订阅」按钮一律不点；若不确定，先停下来问清楚再操作。

---

## 附：本地仍可用的旧启动方式（开发/局域网）

如果你暂时不想上云，或想先在局域网内用 iPad 试，仍可：

```bash
# 后端（监听 0.0.0.0，允许局域网设备访问）
cd backend
.venv/Scripts/python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 前端生产构建 + 同源托管（构建后后端 8000 直接提供页面）
cd frontend
npm run build
```

然后 iPad 访问 `http://<电脑局域网IP>:8000`（Windows 查看 IP：`ipconfig`）。此方式**无 HTTPS、无入口认证**，仅限可信家庭 Wi-Fi 内使用。
