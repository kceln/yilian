"""学习中心业务逻辑：文章查询。

接口层只负责参数收讫与响应包装，查询细节集中在这里，
方便后续被内容管理后台或 AI 批改模块复用。
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, selectinload

from app.models.article import (
    Article,
    ArticleCategory,
    ArticleLevel,
    ArticleSentence,
    ArticleStatus,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ArticleFilters:
    """文章列表筛选条件。"""

    keyword: str | None = None
    category: ArticleCategory | None = None
    level: ArticleLevel | None = None


def _apply_filters(stmt: Select, filters: ArticleFilters) -> Select:
    if filters.keyword:
        # autoescape 避免用户输入 % / _ 被当作通配符
        pattern = filters.keyword.strip()
        if pattern:
            stmt = stmt.where(
                Article.title.contains(pattern, autoescape=True)
                | Article.summary.contains(pattern, autoescape=True)
            )
    if filters.category is not None:
        stmt = stmt.where(Article.category == filters.category)
    if filters.level is not None:
        stmt = stmt.where(Article.level == filters.level)
    return stmt


def list_articles(
    db: Session,
    *,
    filters: ArticleFilters,
    page: int,
    page_size: int,
) -> tuple[list[Article], int]:
    """返回 (当前页文章, 总条数)。只返回已发布文章。"""
    conditions = [Article.status == ArticleStatus.PUBLISHED]

    count_stmt = select(func.count()).select_from(Article).where(*conditions)
    count_stmt = _apply_filters(count_stmt, filters)
    total = int(db.scalar(count_stmt) or 0)

    stmt = select(Article).where(*conditions)
    stmt = _apply_filters(stmt, filters)
    stmt = (
        stmt.order_by(Article.created_at.desc(), Article.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = list(db.scalars(stmt).all())
    return items, total


def get_article_by_slug(db: Session, slug: str) -> Article | None:
    """按 slug 取文章详情（含句子与标注），未发布视为不存在。"""
    stmt = (
        select(Article)
        .where(Article.slug == slug, Article.status == ArticleStatus.PUBLISHED)
        .options(
            selectinload(Article.sentences).selectinload(ArticleSentence.annotations)
        )
    )
    return db.scalars(stmt).first()
