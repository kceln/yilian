"""健康检查接口。"""

from fastapi import APIRouter

from app.core.config import settings
from app.core.response import ApiResponse
from app.schemas.health import HealthData

router = APIRouter(tags=["系统"])


@router.get(
    "/health",
    response_model=ApiResponse[HealthData],
    summary="服务健康检查",
)
def health_check() -> ApiResponse[HealthData]:
    """轻量探活接口，不触碰数据库，用于监控与联调。"""
    return ApiResponse.ok(
        HealthData(status="healthy", project=settings.PROJECT_NAME)
    )
