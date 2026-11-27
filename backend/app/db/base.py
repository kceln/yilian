"""SQLAlchemy 声明式基类。

注意：所有 ORM 模型都必须继承此 Base，Alembic 才能自动发现表结构。
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """全局 ORM 基类。"""

    pass
