"""词汇专项练习接口（第十三阶段，需要 X-Client-Id）。

与题库翻译练习（practice）和单词背诵（study）并列的第三个练习入口。
所有读操作按 user_key 隔离；不存在返回 404，状态冲突返回 409。
"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_user_key
from app.core.response import ApiResponse
from app.db.session import get_db
from app.schemas.common import PageData
from app.schemas.drill import (
    DrillAnswerIn,
    DrillAnswerOut,
    DrillHistoryItem,
    DrillResult,
    DrillSessionOut,
    DrillStartIn,
    DrillStartOut,
)
from app.services import drill_service as service
from app.services.drill_service import DrillStateError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/drill", tags=["词汇专项练习"])


def _not_found(detail: str) -> HTTPException:
    return HTTPException(status_code=404, detail=detail)


# ============================================================
# 练习会话
# ============================================================


@router.post(
    "/sessions",
    response_model=ApiResponse[DrillStartOut],
    summary="创建专项练习（出题）",
)
def start_drill(
    payload: DrillStartIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[DrillStartOut]:
    try:
        result = service.start_drill(
            db,
            user_key=user_key,
            mode=payload.mode,
            scope=payload.scope,
            special=payload.special,
            count=payload.count,
            only_type=payload.only_type,
            seed=payload.seed,
            item_ids=payload.item_ids,
        )
    except DrillStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(
        DrillStartOut(
            session_id=result["session_id"],
            total=result["total"],
            questions=result["questions"],
            skipped=result.get("skipped", []),
        ),
        message="已生成练习",
    )


@router.get(
    "/sessions/{session_id}",
    response_model=ApiResponse[DrillSessionOut],
    summary="练习会话（含已答状态）",
)
def get_drill_session(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[DrillSessionOut]:
    session = service.get_drill_session(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("练习会话不存在")
    return ApiResponse.ok(DrillSessionOut(**session))


@router.post(
    "/sessions/{session_id}/answers",
    response_model=ApiResponse[DrillAnswerOut],
    summary="提交一题答案",
)
def submit_drill_answer(
    session_id: int,
    payload: DrillAnswerIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[DrillAnswerOut]:
    # 先确认会话存在（不存在返回 404，与读接口一致）
    if service.get_drill_session(db, session_id=session_id, user_key=user_key) is None:
        raise _not_found("练习会话不存在")
    try:
        result = service.submit_drill_answer(
            db,
            session_id=session_id,
            user_key=user_key,
            session_item_id=payload.session_item_id,
            client_event_id=payload.client_event_id,
            chosen=payload.chosen,
            response_ms=payload.response_ms,
        )
    except DrillStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(
        DrillAnswerOut(
            is_correct=result["is_correct"],
            correct_answer=result["correct_answer"],
            explanation=result["explanation"],
            progress=result["progress"],
            finished=result["finished"],
            result=DrillResult(**result["result"]) if result["result"] else None,
        )
    )


@router.get(
    "/sessions/{session_id}/result",
    response_model=ApiResponse[DrillResult],
    summary="练习结果",
)
def get_drill_result(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[DrillResult]:
    result = service.get_drill_result(db, session_id=session_id, user_key=user_key)
    if result is None:
        raise _not_found("练习会话不存在或尚未完成")
    return ApiResponse.ok(DrillResult(**result))


# ============================================================
# 本次错题重练
# ============================================================


class WrongItemIdsOut(BaseModel):
    """一次练习中实际答错的词条 id 列表。"""

    item_ids: list[int] = Field(default_factory=list)


@router.get(
    "/sessions/{session_id}/wrong-item-ids",
    response_model=ApiResponse[WrongItemIdsOut],
    summary="本次练习答错的词条 id（用于精确重练）",
)
def get_drill_wrong_item_ids(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[WrongItemIdsOut]:
    item_ids = service.get_drill_wrong_item_ids(
        db, session_id=session_id, user_key=user_key
    )
    return ApiResponse.ok(WrongItemIdsOut(item_ids=item_ids))


# ============================================================
# 历史记录
# ============================================================


@router.get(
    "/sessions",
    response_model=ApiResponse[PageData[DrillHistoryItem]],
    summary="历史练习记录",
)
def list_drill_history(
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PageData[DrillHistoryItem]]:
    items, total = service.list_drill_history(
        db, user_key=user_key, page=page, page_size=page_size
    )
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[DrillHistoryItem](
            items=[DrillHistoryItem(**item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
    )
