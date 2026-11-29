"""v1 版本 API 路由汇总。

新增业务模块时，在这里统一挂载，main.py 保持干净。
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    articles,
    drill,
    health,
    practice,
    practice_session,
    report,
    sentence_practice,
    study,
    system,
    vocabulary,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(system.router)
api_router.include_router(articles.router)
api_router.include_router(practice.router)
api_router.include_router(practice_session.router)
api_router.include_router(vocabulary.router)
api_router.include_router(study.router)
api_router.include_router(drill.router)
api_router.include_router(sentence_practice.router)
api_router.include_router(report.router)
api_router.include_router(admin.router)
