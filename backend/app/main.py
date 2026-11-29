"""FastAPI 应用入口。

职责：创建应用实例、挂载中间件与路由、注册全局异常处理、启动日志。
业务路由一律在 app/api/v1/router.py 汇总后挂载。

生产环境（或存在前端 dist 构建产物时）会额外托管前端静态资源，
使后端与前端同源（同一端口），从而：
- iPad 只需访问一个地址（http://<局域网IP>:8000）；
- 前端用相对路径 /api/v1 请求，无需写死后端 IP，也无需处理跨域。
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.response import ApiResponse
from app.db.session import SessionLocal, mask_database_url
from app.services.admin_service import ensure_initial_admin

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 64)
    logger.info(
        "%s (%s) v%s 正在启动",
        settings.PROJECT_NAME,
        settings.PROJECT_NAME_CN,
        settings.VERSION,
    )
    logger.info("运行环境 : %s", settings.ENVIRONMENT)
    logger.info("数据库   : %s", mask_database_url(settings.database_url))
    logger.info("接口前缀 : %s", settings.API_V1_PREFIX)
    logger.info("接口文档 : http://%s:%s/docs", settings.HOST, settings.PORT)
    logger.info("=" * 64)

    # 启动时确保初始管理员存在（凭据来自环境变量，仅存哈希）
    if settings.ADMIN_PASSWORD:
        with SessionLocal() as db:
            ensure_initial_admin(db)
            db.commit()
        logger.info("已确保初始管理员账号存在：%s", settings.ADMIN_USERNAME)
    else:
        logger.warning("未设置 ADMIN_PASSWORD，管理后台暂不可用")

    yield
    logger.info("%s 已停止", settings.PROJECT_NAME)


# 生产环境关闭接口文档，避免对外暴露 API 结构与参数细节；
# 开发环境保留 /docs、/redoc、/openapi.json 便于联调。
_is_production = settings.ENVIRONMENT.lower() == "production"
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="译练 CET —— 大学英语四六级翻译智能学习平台",
    version=settings.VERSION,
    docs_url=None if _is_production else "/docs",
    redoc_url=None if _is_production else "/redoc",
    openapi_url=None if _is_production else "/openapi.json",
    lifespan=lifespan,
)

# ---------- 跨域 ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- 全局异常处理：保证任何错误都返回统一结构 ----------
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    logger.warning("HTTP %s -> %s %s", exc.status_code, request.method, request.url.path)
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder(
            ApiResponse.fail(code=exc.status_code, message=str(exc.detail))
        ),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning("参数校验失败 -> %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=422,
        content=jsonable_encoder(
            ApiResponse.fail(code=422, message="参数校验失败", data=exc.errors())
        ),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("未捕获异常 -> %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content=jsonable_encoder(
            ApiResponse.fail(code=500, message="服务器内部错误")
        ),
    )


# ---------- 路由 ----------
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


# ---------- 前端静态资源托管（生产 / 局域网 / 云部署） ----------
# 前端已用 `npm run build` 产出 dist 后，后端同源托管它，实现单端口访问。
# 方案（避免 mount("/") 吞掉 /api 错误路径）：
#   1) 单独挂载 /assets（JS/CSS 等带哈希资源）；
#   2) 显式提供 dist 根级文件（favicon.svg、icons.svg 等）；
#   3) 根路径 "/" 返回 index.html；
#   4) 其余非 /api 的 history 路径回退到 index.html（SPA 路由）；
#   5) 若 dist 不存在，则跳过，后端以纯 API 模式运行（开发阶段正常）。
_static_dir = Path(settings.STATIC_DIR).resolve()
_index_html = _static_dir / "index.html"
_has_frontend = _index_html.is_file()

if _has_frontend:
    _assets_dir = _static_dir / "assets"
    if _assets_dir.is_dir():
        app.mount(
            "/assets",
            StaticFiles(directory=_assets_dir),
            name="frontend-assets",
        )

    @app.get("/", include_in_schema=False)
    async def serve_index():
        return FileResponse(_index_html)

    # SPA history 回退：除 /api 与已挂载静态资源外，其余路径返回 index.html。
    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        # /api 前缀走 API 路由，未命中则返回 JSON 404，绝不回退到 SPA
        if full_path.startswith("api/"):
            raise StarletteHTTPException(status_code=404, detail="接口不存在")

        # 生产环境关闭的文档/OpenAPI 路径，明确拒绝而非回退到首页
        if _is_production and full_path in ("docs", "redoc", "openapi.json"):
            raise StarletteHTTPException(status_code=404, detail="资源不存在")

        # dist 根级真实文件（favicon.svg、icons.svg 等）直接返回
        candidate = (_static_dir / full_path).resolve()
        if candidate.is_file() and candidate.is_relative_to(_static_dir):
            return FileResponse(candidate)

        # 带扩展名（.js/.css/.png 等）却未命中，说明资源真缺失，返回 404
        if "." in full_path.rsplit("/", 1)[-1]:
            raise StarletteHTTPException(status_code=404, detail="资源不存在")

        # 其余路径（history 路由）回退到 index.html
        return FileResponse(_index_html)

    logger.info("前端静态资源已挂载：%s", _static_dir)
else:
    logger.info("未找到前端构建产物（%s），以纯 API 模式运行", _static_dir)
