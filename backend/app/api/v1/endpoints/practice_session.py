"""真题专项练习接口（需要 X-Client-Id）。

只做「一次组卷多题、整套连续练习、用户自评」，不做 AI 批改 / 评分 / 生成译文。
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_user_key
from app.core.response import ApiResponse
from app.db.session import get_db
from app.schemas.common import PageData
from app.schemas.practice_session import (
    PracticeDraftIn,
    PracticeResultOut,
    PracticeSessionListItem,
    PracticeSessionOut,
    PracticeSessionStartIn,
    PracticeStatsOut,
    PracticeSubmitIn,
    PracticeSubmitOut,
)
from app.services import practice_session_service as service
from app.services.practice_session_service import (
    PracticeSessionFilters,
    PracticeSessionStateError,
)

router = APIRouter(prefix="/practice-sessions", tags=["真题专项练习"])

MAX_PAGE_SIZE = 50


def _not_found(detail: str) -> HTTPException:
    return HTTPException(status_code=404, detail=detail)


@router.post(
    "/sessions",
    response_model=ApiResponse[PracticeSessionOut],
    summary="开始专项练习（组卷）",
)
def start_session(
    payload: PracticeSessionStartIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PracticeSessionOut]:
    try:
        session = service.start_session(
            db,
            user_key=user_key,
            filters=PracticeSessionFilters(
                exam_type=payload.exam_type,
                source_type=payload.source_type,
                topic=payload.topic,
                exam_year=payload.exam_year,
                exam_session=payload.exam_session,
                mode=payload.mode,
            ),
            count=payload.count,
            question_ids=payload.question_ids,
            seed=payload.seed,
        )
    except PracticeSessionStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(service.build_session_out(db, session, user_key=user_key), message="已开始专项练习")


@router.get(
    "/sessions/{session_id}",
    response_model=ApiResponse[PracticeSessionOut],
    summary="会话详情（恢复）",
)
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PracticeSessionOut]:
    session = service.get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    return ApiResponse.ok(service.build_session_out(db, session, user_key=user_key))


@router.put(
    "/sessions/{session_id}/drafts",
    response_model=ApiResponse[PracticeSubmitOut],
    summary="保存草稿",
)
def save_draft(
    session_id: int,
    payload: PracticeDraftIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PracticeSubmitOut]:
    session = service.get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    try:
        item = service.save_draft(
            db,
            session=session,
            session_item_id=payload.session_item_id,
            user_key=user_key,
            translation=payload.translation,
        )
    except PracticeSessionStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(
        PracticeSubmitOut(
            session_item_id=item.id,
            status=item.status,
            self_rating=item.self_rating,
            submitted_at=item.submitted_at,
        ),
        message="草稿已保存",
    )


@router.post(
    "/sessions/{session_id}/submit",
    response_model=ApiResponse[PracticeSubmitOut],
    summary="提交一题（译文 + 自评）",
)
def submit(
    session_id: int,
    payload: PracticeSubmitIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PracticeSubmitOut]:
    session = service.get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    try:
        item = service.submit(
            db,
            session=session,
            session_item_id=payload.session_item_id,
            user_key=user_key,
            translation=payload.translation,
            self_rating=payload.self_rating,
        )
    except PracticeSessionStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(
        PracticeSubmitOut(
            session_item_id=item.id,
            status=item.status,
            self_rating=item.self_rating,
            submitted_at=item.submitted_at,
        ),
        message="已提交",
    )


@router.get(
    "/sessions/{session_id}/result",
    response_model=ApiResponse[PracticeResultOut],
    summary="会话结果（含参考译文）",
)
def get_result(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PracticeResultOut]:
    session = service.get_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    return ApiResponse.ok(PracticeResultOut(**service.build_result(db, session=session, user_key=user_key)))


@router.get(
    "/sessions",
    response_model=ApiResponse[PageData[PracticeSessionListItem]],
    summary="历史专项练习记录",
)
def list_sessions(
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = 10,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PageData[PracticeSessionListItem]]:
    items, total = service.list_sessions(
        db, user_key=user_key, page=page, page_size=page_size
    )
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[PracticeSessionListItem](
            items=[PracticeSessionListItem(**item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
    )


@router.get(
    "/stats",
    response_model=ApiResponse[PracticeStatsOut],
    summary="真题专项练习统计（学习中心联动）",
)
def get_stats(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PracticeStatsOut]:
    return ApiResponse.ok(PracticeStatsOut(**service.build_stats(db, user_key=user_key)))
