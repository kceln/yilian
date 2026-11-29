"""FastAPI 应用入口。

职责：创建应用实例、挂载中间件与路由、注册全局异常处理、启动日志。
业务路由一律在 app/api/v1/router.py 汇总后挂载。
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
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
