"""学习中心：文章列表与详情接口。"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.response import ApiResponse
from app.core.taxonomy import (
    CATEGORY_LABELS,
    CATEGORY_ORDER,
    LEVEL_LABELS,
    LEVEL_ORDER,
)
from app.db.session import get_db
from app.models.article import ArticleCategory, ArticleLevel
from app.schemas.article import (
    ArticleDetail,
    ArticleListItem,
    ArticleTaxonomy,
    TaxonomyOption,
)
from app.schemas.common import PageData
from app.services.article_service import ArticleFilters, get_article_by_slug, list_articles

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/articles", tags=["学习中心"])

DEFAULT_PAGE_SIZE = 6
MAX_PAGE_SIZE = 50


@router.get(
    "/taxonomy",
    response_model=ApiResponse[ArticleTaxonomy],
    summary="文章筛选字典",
)
def get_article_taxonomy() -> ApiResponse[ArticleTaxonomy]:
    """返回分类与难度的代码 / 中文名，供前端筛选栏渲染。

    中文名只在后端维护一份，前端不重复定义，避免两端命名漂移。
    """
    return ApiResponse.ok(
        ArticleTaxonomy(
            categories=[
                TaxonomyOption(code=code.value, label=CATEGORY_LABELS[code])
                for code in CATEGORY_ORDER
            ],
            levels=[
                TaxonomyOption(code=code.value, label=LEVEL_LABELS[code])
                for code in LEVEL_ORDER
            ],
        )
    )


@router.get(
    "",
    response_model=ApiResponse[PageData[ArticleListItem]],
    summary="文章列表",
)
def get_article_list(
    keyword: Annotated[
        str | None, Query(max_length=50, description="标题 / 简介关键词")
    ] = None,
    category: Annotated[
        ArticleCategory | None, Query(description="文章分类")
    ] = None,
    level: Annotated[ArticleLevel | None, Query(description="难度等级")] = None,
    page: Annotated[int, Query(ge=1, le=1000, description="页码，从 1 开始")] = 1,
    page_size: Annotated[
        int, Query(ge=1, le=MAX_PAGE_SIZE, description="每页数量")
    ] = DEFAULT_PAGE_SIZE,
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[ArticleListItem]]:
    """已发布文章的分页列表，支持关键词 + 分类 + 难度组合筛选。"""
    items, total = list_articles(
        db,
        filters=ArticleFilters(keyword=keyword, category=category, level=level),
        page=page,
        page_size=page_size,
    )
    pages = (total + page_size - 1) // page_size if total else 0

    return ApiResponse.ok(
        PageData[ArticleListItem](
            items=[ArticleListItem.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
    )


@router.get(
    "/{slug}",
    response_model=ApiResponse[ArticleDetail],
    summary="文章详情（双语逐句 + 重点标注）",
)
def get_article_detail(
    slug: str,
    db: Session = Depends(get_db),
) -> ApiResponse[ArticleDetail]:
    """按 slug 返回文章全文。未发布或不存在统一返回 404，不泄露内部状态。"""
    article = get_article_by_slug(db, slug)
    if article is None:
        raise HTTPException(status_code=404, detail="文章不存在或尚未发布")

    return ApiResponse.ok(ArticleDetail.model_validate(article))
