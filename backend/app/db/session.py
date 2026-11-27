"""数据库引擎与会话管理。

开发环境默认 SQLite，生产环境通过 DATABASE_URL 切换到 PostgreSQL，
业务代码无需改动。
"""

import logging
from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)

# SQLite 在多线程下需要关闭 check_same_thread；PostgreSQL 不需要该参数
_connect_args: dict = {}
if settings.is_sqlite:
    _connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.database_url,
    echo=False,
    future=True,
    pool_pre_ping=True,
    connect_args=_connect_args,
)


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record) -> None:  # noqa: ANN001
    """为 SQLite 打开外键约束。

    这不是可选优化。SQLite 默认**不执行**外键约束，意味着模型里声明的
    `ondelete="CASCADE"` 在开发环境完全无效：删掉一条练习记录，它的批改记录
    会变成孤儿行留在库里。

    实测确认过这个问题（清理测试数据时批改记录没跟着删）。加上这个 PRAGMA 之后，
    SQLite 的行为与 PostgreSQL 对齐，开发环境不会再掩盖数据一致性问题。
    """
    # 按实际连接类型判断，而不是看配置：测试库也是 SQLite，同样需要这个开关
    if "sqlite3" not in type(dbapi_connection).__module__:
        return
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
    finally:
        cursor.close()

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=Session,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI 依赖注入：每个请求一个独立会话，请求结束自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def mask_database_url(url: str) -> str:
    """脱敏数据库连接串，避免日志 / 接口泄露密码。"""
    if "@" not in url:
        return url
    scheme, _, rest = url.partition("://")
    credentials, _, host_part = rest.rpartition("@")
    if ":" in credentials:
        user = credentials.split(":", 1)[0]
        credentials = f"{user}:***"
    return f"{scheme}://{credentials}@{host_part}"


# 注册写入期内容校验（重点标注字符位置等）。
# 放在模块末尾导入，避免与 models 的导入顺序形成循环依赖。
from app.db.validators import register_content_validators  # noqa: E402

register_content_validators()
