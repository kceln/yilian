# ============================================================
# 译练 CET - 生产镜像（多阶段构建）
#   Stage 1: 构建前端 Vue 3 生产产物（dist）
#   Stage 2: 安装后端依赖，托管前端 dist，运行 FastAPI
# 说明：
#   - 兼容 ARM64（Oracle Ampere A1）与 AMD64 架构；
#   - SQLite 数据库放在 /data 卷，不写入镜像临时文件系统；
#   - 以非 root 用户运行，降低容器逃逸风险。
# ============================================================

# ---------- Stage 1: 前端构建 ----------
FROM node:22-alpine AS frontend-builder

WORKDIR /build/frontend

# 先复制依赖清单，利用 Docker 层缓存
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

# 复制前端源码并构建
COPY frontend/ ./
# 生产构建：类型检查 + vite build，产出 dist/
RUN npm run build


# ---------- Stage 2: 后端运行时 ----------
FROM python:3.13-slim AS runtime

# 避免交互式安装提示，并设国内时区
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Asia/Shanghai

WORKDIR /app

# 安装后端依赖（先复制 requirements 利用缓存）
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# 复制后端应用代码
COPY backend/ ./

# 复制前端构建产物到 backend 同级的 frontend/dist（config.py 的 STATIC_DIR 默认指向这里）
COPY --from=frontend-builder /build/frontend/dist ./frontend/dist

# 建数据目录并授权给非 root 用户
RUN mkdir -p /data && \
    addgroup --system app && adduser --system --ingroup app app && \
    chown -R app:app /app /data

# 数据目录挂载点（SQLite 持久化卷）
VOLUME ["/data"]

# 默认以非 root 用户运行
USER app

# 健康检查：轻量探活，不触碰数据库
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=3)" || exit 1

# 生产启动：单 worker 足够（个人使用、极低并发），多 worker 会争抢 SQLite 写锁
# 监听 0.0.0.0 供 Caddy 反代；端口由环境变量 PORT 控制，默认 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]
