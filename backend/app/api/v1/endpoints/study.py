"""学习与复习接口（需要 X-Client-Id）。

所有读操作严格按 user_key 隔离；不存在的会话 / 条目返回 404，
状态冲突返回 409。进度、档位、时间全部以服务端返回为准。
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_user_key
from app.core.response import ApiResponse
from app.db.session import get_db
from app.models.study import MasteryStatus, Rating, StudySessionKind
from app.schemas.common import PageData
from app.schemas.study import (
    AnswerIn,
    AnswerOut,
    ReciteScope,
    SessionListItem,
    SessionStartIn,
    SessionStartOut,
    StudyOverview,
    StudySettingsIn,
    StudySettingsOut,
    VocabularyListBucket,
    WeaknessItemOut,
    WrongBookCenter,
    WrongBookDetailItem,
    WrongBookItem,
    WrongBookStats,
)
from app.services import study_service as service
from app.services.study_service import StudyStateError

router = APIRouter(prefix="/study", tags=["学习与复习"])


def _not_found(detail: str) -> HTTPException:
    return HTTPException(status_code=404, detail=detail)


# ============================================================
# 首页
# ============================================================

@router.get(
    "/overview",
    response_model=ApiResponse[StudyOverview],
    summary="学习中心首页统计",
)
def get_overview(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[StudyOverview]:
    return ApiResponse.ok(service.build_overview(db, user_key=user_key))


@router.get(
    "/settings",
    response_model=ApiResponse[StudySettingsOut],
    summary="我的学习设置",
)
def get_settings(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[StudySettingsOut]:
    settings = service.get_or_create_settings(db, user_key=user_key)
    return ApiResponse.ok(
        StudySettingsOut(
            target_exam_type=settings.target_exam_type,
            daily_new_limit=settings.daily_new_limit,
            daily_review_limit=settings.daily_review_limit,
        )
    )


@router.put(
    "/settings",
    response_model=ApiResponse[StudySettingsOut],
    summary="更新学习设置",
)
def update_settings(
    payload: StudySettingsIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[StudySettingsOut]:
    settings = service.get_or_create_settings(db, user_key=user_key)
    if payload.target_exam_type is not None:
        settings.target_exam_type = payload.target_exam_type
    if payload.daily_new_limit is not None:
        settings.daily_new_limit = payload.daily_new_limit
    if payload.daily_review_limit is not None:
        settings.daily_review_limit = payload.daily_review_limit
    db.commit()
    db.refresh(settings)
    return ApiResponse.ok(
        StudySettingsOut(
            target_exam_type=settings.target_exam_type,
            daily_new_limit=settings.daily_new_limit,
            daily_review_limit=settings.daily_review_limit,
        )
    )


# ============================================================
# 背诵会话
# ============================================================

@router.post(
    "/sessions",
    response_model=ApiResponse[SessionStartOut],
    summary="开始或恢复背诵会话",
)
def start_session(
    payload: SessionStartIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[SessionStartOut]:
    scope = None
    if payload.scope is not None:
        scope = {
            "exam_type": payload.scope.exam_type.value if payload.scope.exam_type else None,
            "topic": payload.scope.topic,
            "item_type": payload.scope.item_type,
        }
    result = service.start_session(
        db,
        user_key=user_key,
        scope=scope,
        count=payload.count,
    )
    message = "已恢复进行中的会话" if result.resumed else "已开始背诵"
    return ApiResponse.ok(result, message=message)


@router.get(
    "/sessions/{session_id}",
    response_model=ApiResponse[SessionStartOut],
    summary="会话详情（恢复）",
)
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[SessionStartOut]:
    session = service.get_session_state(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("会话不存在")
    # 复用 start_session 的展示逻辑，但直接读已存在的会话
    from app.schemas.study import SessionSummary
    from app.core.taxonomy import STUDY_SESSION_KIND_LABELS

    items = sorted(session.items, key=lambda x: x.position)
    answered = sum(1 for i in items if i.status.value == "answered")
    correct = sum(1 for i in items if i.status.value == "answered" and (i.payload or {}).get("correct"))
    current = service._next_prompt(db, session)
    today = service.today_str()
    return ApiResponse.ok(
        SessionStartOut(
            session=SessionSummary(
                id=session.id, kind=session.kind, status=session.status,
                total=len(items), answered=answered, correct=correct,
            ),
            current=current,
            today_new_learned=service._count_new_learned_today(db, user_key, today),
            today_new_target=service.get_or_create_settings(db, user_key=user_key).daily_new_limit,
            remaining=len(items) - answered,
            resumed=True,
        )
    )


@router.post(
    "/sessions/{session_id}/answers",
    response_model=ApiResponse[AnswerOut],
    summary="提交一题评分",
)
def submit_answer(
    session_id: int,
    payload: AnswerIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[AnswerOut]:
    session = service.get_session_state(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("会话不存在")
    try:
        result = service.submit_answer(
            db,
            session=session,
            session_item_id=payload.session_item_id,
            client_event_id=payload.client_event_id,
            rating=payload.rating,
            response_ms=payload.response_ms,
        )
    except StudyStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(result)


@router.post(
    "/sessions/{session_id}/abandon",
    response_model=ApiResponse[None],
    summary="放弃会话",
)
def abandon_session(
    session_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[None]:
    session = service.get_session_state(db, session_id=session_id, user_key=user_key)
    if session is None:
        raise _not_found("会话不存在")
    service.abandon_session(db, session=session)
    return ApiResponse.ok(None, message="已退出本次背诵")


@router.get(
    "/sessions",
    response_model=ApiResponse[PageData[SessionListItem]],
    summary="历史会话",
)
def list_sessions(
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PageData[SessionListItem]]:
    from sqlalchemy import func, select
    from app.models.study import VocabularyStudySession

    total = int(
        db.scalar(
            select(func.count()).select_from(VocabularyStudySession).where(
                VocabularyStudySession.user_key == user_key
            )
        )
        or 0
    )
    sessions = db.execute(
        select(VocabularyStudySession)
        .where(VocabularyStudySession.user_key == user_key)
        .order_by(VocabularyStudySession.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()

    items = []
    for s in sessions:
        answered = sum(1 for i in s.items if i.status.value == "answered")
        correct = sum(1 for i in s.items if i.status.value == "answered" and (i.payload or {}).get("correct"))
        items.append(
            SessionListItem(
                id=s.id, kind=s.kind, status=s.status, study_date=s.study_date,
                total=len(s.items), answered=answered, correct=correct,
                finished_at=s.finished_at, created_at=s.created_at,
            )
        )
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[SessionListItem](
            items=items, total=total, page=page, page_size=page_size, pages=pages
        )
    )


# ============================================================
# 错词本与列表
# ============================================================

@router.get(
    "/wrong-book",
    response_model=ApiResponse[list[WrongBookItem]],
    summary="错词本",
)
def get_wrong_book(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[list[WrongBookItem]]:
    return ApiResponse.ok(service.list_wrong_book(db, user_key=user_key))


@router.get(
    "/wrong-book/center",
    response_model=ApiResponse[WrongBookCenter],
    summary="错词强化中心（统计 + 筛选排序搜索）",
)
def get_wrong_book_center(
    topic: Annotated[str | None, Query()] = None,
    exam_type: Annotated[str | None, Query()] = None,
    item_type: Annotated[str | None, Query()] = None,
    sort: Annotated[str, Query()] = "recent",
    keyword: Annotated[str | None, Query()] = None,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[WrongBookCenter]:
    result = service.build_wrong_book_center(
        db,
        user_key=user_key,
        topic=topic,
        exam_type=exam_type,
        item_type=item_type,
        sort=sort,
        keyword=keyword,
    )
    return ApiResponse.ok(
        WrongBookCenter(
            stats=WrongBookStats(**result["stats"]),
            items=[WrongBookDetailItem(**item) for item in result["items"]],
            total=result["total"],
        )
    )


@router.get(
    "/weakness",
    response_model=ApiResponse[list[WeaknessItemOut]],
    summary="薄弱词汇列表",
)
def get_weakness(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[list[WeaknessItemOut]]:
    from app.services import weakness_service

    items = weakness_service.list_weakness(db, user_key=user_key)
    return ApiResponse.ok([WeaknessItemOut(**item) for item in items])


@router.get(
    "/due",
    response_model=ApiResponse[list[VocabularyListBucket]],
    summary="待复习列表",
)
def get_due(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[list[VocabularyListBucket]]:
    return ApiResponse.ok(service.list_bucket(db, user_key=user_key, due_only=True))


@router.get(
    "/mastered",
    response_model=ApiResponse[list[VocabularyListBucket]],
    summary="已掌握列表",
)
def get_mastered(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[list[VocabularyListBucket]]:
    return ApiResponse.ok(
        service.list_bucket(db, user_key=user_key, statuses=[MasteryStatus.MASTERED])
    )


@router.get(
    "/fuzzy",
    response_model=ApiResponse[list[VocabularyListBucket]],
    summary="模糊词汇列表",
)
def get_fuzzy(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[list[VocabularyListBucket]]:
    return ApiResponse.ok(
        service.list_bucket(db, user_key=user_key, statuses=[MasteryStatus.UNFAMILIAR])
    )
