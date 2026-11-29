"""句子级翻译练习接口（需要 X-Client-Id）。

只使用已发布文章的中英对照句；参考译文即句子对应语言原文，不做 AI 批改。
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_user_key
from app.core.response import ApiResponse
from app.db.session import get_db
from app.schemas.common import PageData
from app.schemas.sentence_practice import (
    SentenceDraftIn,
    SentenceResultOut,
    SentenceSessionListItem,
    SentenceSessionOut,
    SentenceStatsOut,
    SentenceSubmissionOut,
    SentenceSubmitIn,
    SentencePracticeStartIn,
)
from app.services import sentence_practice_service as service
from app.services.sentence_practice_service import SentenceFilters, SentenceStateError

router = APIRouter(prefix="/sentence-practice", tags=["句子翻译练习"])

MAX_PAGE_SIZE = 50


def _not_found(detail: str) -> HTTPException:
    return HTTPException(status_code=404, detail=detail)


@router.post(
    "/sessions",
    response_model=ApiResponse[SentenceSessionOut],
    summary="开始句子练习",
)
def start_session(
    payload: SentencePracticeStartIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[SentenceSessionOut]:
    try:
        session = service.start_session(
            db,
            user_key=user_key,
            filters=SentenceFilters(
                direction=payload.direction,
                exam_type=payload.exam_type,
                topic=payload.topic,
                source_type=payload.source_type,
                mode=payload.mode,
            ),
            count=payload.count,
            sentence_ids=payload.sentence_ids,
            seed=payload.seed,
        )
    except SentenceStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(service.build_session_out(db, session, user_key=user_key), message="已开始练习")


@router.get(
    "/sessions/{session_id}",
    response_model=ApiResponse[SentenceSessionOut],
    summary="会话详情（恢复）",
)
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[SentenceSessionOut]:
    session = service.get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    return ApiResponse.ok(service.build_session_out(db, session, user_key=user_key))


@router.put(
    "/sessions/{session_id}/drafts",
    response_model=ApiResponse[SentenceSubmissionOut],
    summary="保存草稿",
)
def save_draft(
    session_id: int,
    payload: SentenceDraftIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[SentenceSubmissionOut]:
    session = service.get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    try:
        submission = service.save_draft(
            db,
            session=session,
            session_item_id=payload.session_item_id,
            user_key=user_key,
            translation=payload.translation,
        )
    except SentenceStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(
        SentenceSubmissionOut(
            session_item_id=submission.session_item_id,
            status=submission.status,
            self_rating=submission.self_rating,
            submitted_at=submission.submitted_at,
        ),
        message="草稿已保存",
    )


@router.post(
    "/sessions/{session_id}/submit",
    response_model=ApiResponse[SentenceSubmissionOut],
    summary="提交一句（译文 + 自评）",
)
def submit(
    session_id: int,
    payload: SentenceSubmitIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[SentenceSubmissionOut]:
    session = service.get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    try:
        submission = service.submit(
            db,
            session=session,
            session_item_id=payload.session_item_id,
            user_key=user_key,
            translation=payload.translation,
            self_rating=payload.self_rating,
        )
    except SentenceStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(
        SentenceSubmissionOut(
            session_item_id=submission.session_item_id,
            status=submission.status,
            self_rating=submission.self_rating,
            submitted_at=submission.submitted_at,
        ),
        message="已提交",
    )


@router.get(
    "/sessions/{session_id}/result",
    response_model=ApiResponse[SentenceResultOut],
    summary="会话结果（含参考译文与重点词汇）",
)
def get_result(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[SentenceResultOut]:
    session = service.get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    return ApiResponse.ok(SentenceResultOut(**service.build_result(db, session=session, user_key=user_key)))


@router.get(
    "/sessions",
    response_model=ApiResponse[PageData[SentenceSessionListItem]],
    summary="历史句子练习记录",
)
def list_sessions(
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = 10,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PageData[SentenceSessionListItem]]:
    items, total = service.list_sessions(
        db, user_key=user_key, page=page, page_size=page_size
    )
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[SentenceSessionListItem](
            items=[SentenceSessionListItem(**item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
    )


@router.get(
    "/stats",
    response_model=ApiResponse[SentenceStatsOut],
    summary="句子练习统计（学习中心联动）",
)
def get_stats(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[SentenceStatsOut]:
    return ApiResponse.ok(SentenceStatsOut(**service.build_stats(db, user_key=user_key)))
