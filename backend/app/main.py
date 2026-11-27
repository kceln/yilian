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
from app.db.session import mask_database_url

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
    yield
    logger.info("%s 已停止", settings.PROJECT_NAME)


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="译练 CET —— 大学英语四六级翻译智能学习平台",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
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
