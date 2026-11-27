"""项目根信息接口。"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.response import ApiResponse
from app.db.health import ping
from app.db.session import get_db
from app.schemas.health import ProjectInfo

router = APIRouter(tags=["系统"])


@router.get(
    "/",
    response_model=ApiResponse[ProjectInfo],
    summary="项目基本信息",
)
def project_info(db: Session = Depends(get_db)) -> ApiResponse[ProjectInfo]:
    """返回项目元信息，同时执行一次数据库连通性检测。"""
    return ApiResponse.ok(
        ProjectInfo(
            name=settings.PROJECT_NAME,
            name_cn=settings.PROJECT_NAME_CN,
            version=settings.VERSION,
            environment=settings.ENVIRONMENT,
            api_prefix=settings.API_V1_PREFIX,
            docs_url="/docs",
            database=ping(db),
        )
    )
