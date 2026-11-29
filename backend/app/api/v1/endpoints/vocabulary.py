"""词汇库内容接口（公开，不需要 X-Client-Id）。

只下发「已审核 + 已发布」的条目；草稿、待审核、未发布内容对普通用户
一律 404 / 不出现在列表（宁缺勿假）。详情接口可选带 X-Client-Id 以返回
「我的学习状态」，不带则 my_state 为 null。
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from app.core.response import ApiResponse
from app.core.taxonomy import (
    EXAM_TYPE_ORDER,
    PART_OF_SPEECH_ORDER,
    PART_OF_SPEECH_LABELS,
    VOCABULARY_DIFFICULTY_LABELS,
    VOCABULARY_DIFFICULTY_ORDER,
    VOCABULARY_ITEM_TYPE_LABELS,
    VOCABULARY_TOPIC_LABELS,
    VOCABULARY_TOPIC_ORDER,
)
from app.db.session import get_db
from app.models.practice import ExamType
from app.models.vocabulary import (
    PartOfSpeech,
    VocabularyDifficulty,
    VocabularyItemType,
    VocabularyTopic,
)
from app.schemas.common import PageData
from app.schemas.vocabulary import (
    VocabularyDetail,
    VocabularyListItem,
    VocabularyOption,
    VocabularyTaxonomy,
)
from app.services import vocabulary_service as service
from app.services.vocabulary_service import VocabularyFilters

router = APIRouter(prefix="/vocabulary", tags=["词汇库"])

DEFAULT_PAGE_SIZE = 12
MAX_PAGE_SIZE = 50


@router.get(
    "/taxonomy",
    response_model=ApiResponse[VocabularyTaxonomy],
    summary="词汇筛选字典",
)
def get_vocabulary_taxonomy(
    db: Session = Depends(get_db),
) -> ApiResponse[VocabularyTaxonomy]:
    def option(code: str, label: str, count: int = 0) -> VocabularyOption:
        return VocabularyOption(code=code, label=label, count=count)

    return ApiResponse.ok(
        VocabularyTaxonomy(
            topics=[
                option(t.value, VOCABULARY_TOPIC_LABELS[t]) for t in VOCABULARY_TOPIC_ORDER
            ],
            exam_types=[
                option(e.value, e.value == "cet4" and "四级" or "六级") for e in EXAM_TYPE_ORDER
            ],
            parts_of_speech=[
                option(p.value, PART_OF_SPEECH_LABELS[p]) for p in PART_OF_SPEECH_ORDER
            ],
            item_types=[
                option(t.value, VOCABULARY_ITEM_TYPE_LABELS[t]) for t in VocabularyItemType
            ],
            difficulties=[
                option(d.value, VOCABULARY_DIFFICULTY_LABELS[d])
                for d in VOCABULARY_DIFFICULTY_ORDER
            ],
        )
    )


@router.get(
    "",
    response_model=ApiResponse[PageData[VocabularyListItem]],
    summary="词汇列表",
)
def get_vocabulary_list(
    keyword: Annotated[str | None, Query(max_length=50)] = None,
    exam_type: Annotated[ExamType | None, Query()] = None,
    topic: Annotated[VocabularyTopic | None, Query()] = None,
    part_of_speech: Annotated[PartOfSpeech | None, Query()] = None,
    item_type: Annotated[VocabularyItemType | None, Query()] = None,
    difficulty: Annotated[VocabularyDifficulty | None, Query()] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = DEFAULT_PAGE_SIZE,
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[VocabularyListItem]]:
    items, total = service.list_vocabulary(
        db,
        filters=VocabularyFilters(
            keyword=keyword,
            exam_type=exam_type,
            topic=topic,
            part_of_speech=part_of_speech,
            item_type=item_type,
            difficulty=difficulty,
        ),
        page=page,
        page_size=page_size,
    )
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[VocabularyListItem](
            items=items, total=total, page=page, page_size=page_size, pages=pages
        )
    )


@router.get(
    "/{item_id}",
    response_model=ApiResponse[VocabularyDetail],
    summary="词汇详情",
)
def get_vocabulary_detail(
    item_id: int,
    db: Session = Depends(get_db),
    x_client_id: Annotated[
        str | None, Header(alias="X-Client-Id")
    ] = None,
) -> ApiResponse[VocabularyDetail]:
    item = service.get_vocabulary(db, item_id)
    if item is None:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="词条不存在或尚未开放")
    # 详情可选返回我的状态：带 X-Client-Id 且合法时才查
    user_key = None
    if x_client_id:
        from app.api.deps import CLIENT_ID_PATTERN

        if CLIENT_ID_PATTERN.match(x_client_id.strip()):
            user_key = x_client_id.strip()
    return ApiResponse.ok(service.build_detail(db, item, user_key=user_key))
