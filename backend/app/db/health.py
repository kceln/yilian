"""数据库连通性检测。"""

import logging
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import engine, mask_database_url
from app.schemas.health import DatabaseInfo

logger = logging.getLogger(__name__)


def _describe_url() -> str:
    """生成便于人阅读的连接串：SQLite 只显示文件名，PostgreSQL 显示脱敏串。"""
    url = engine.url
    if url.get_backend_name() == "sqlite":
        database = url.database or ":memory:"
        if database == ":memory:":
            return "sqlite:///:memory:"
        return f"sqlite:///{Path(database).name}"
    return mask_database_url(url.render_as_string(hide_password=False))


def ping(db: Session) -> DatabaseInfo:
    """执行一次 SELECT 1，判断数据库是否真正可用。"""
    try:
        db.execute(text("SELECT 1"))
        return DatabaseInfo(
            connected=True,
            dialect=engine.dialect.name,
            url_masked=_describe_url(),
            error=None,
        )
    except Exception as exc:  # noqa: BLE001 - 需要把失败原因返回给前端
        logger.error("数据库连接检测失败: %s", exc)
        return DatabaseInfo(
            connected=False,
            dialect=engine.dialect.name,
            url_masked=_describe_url(),
            error=str(exc),
        )
