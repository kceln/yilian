"""综合学习报告与学习目标接口（第十七阶段）。"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_user_key
from app.core.response import ApiResponse
from app.db.session import get_db
from app.schemas.report import ReportOut, StudyGoalIn, StudyGoalOut
from app.services import report_service

router = APIRouter(prefix="/report", tags=["学习报告"])

_RANGE_KEYS = {"today", "7d", "30d", "all"}


@router.get(
    "/overview",
    response_model=ApiResponse[ReportOut],
    summary="综合学习报告（今日 / 7天 / 30天 / 累计）",
)
def get_report(
    range: Annotated[str, Query(alias="range", description="today / 7d / 30d / all")] = "all",
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[ReportOut]:
    range_key = range if range in _RANGE_KEYS else "all"
    data = report_service.build_report(db, user_key=user_key, range_key=range_key)
    return ApiResponse.ok(ReportOut(**data))


@router.get(
    "/goals",
    response_model=ApiResponse[StudyGoalOut],
    summary="读取学习目标",
)
def get_goals(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[StudyGoalOut]:
    goal = report_service.get_or_create_goal(db, user_key=user_key)
    return ApiResponse.ok(
        StudyGoalOut(
            daily_new_words=goal.daily_new_words,
            daily_review_words=goal.daily_review_words,
            daily_drill_questions=goal.daily_drill_questions,
            daily_sentences=goal.daily_sentences,
        )
    )


@router.put(
    "/goals",
    response_model=ApiResponse[StudyGoalOut],
    summary="更新学习目标",
)
def update_goals(
    payload: StudyGoalIn,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[StudyGoalOut]:
    goal = report_service.get_or_create_goal(db, user_key=user_key)
    if payload.daily_new_words is not None:
        goal.daily_new_words = payload.daily_new_words
    if payload.daily_review_words is not None:
        goal.daily_review_words = payload.daily_review_words
    if payload.daily_drill_questions is not None:
        goal.daily_drill_questions = payload.daily_drill_questions
    if payload.daily_sentences is not None:
        goal.daily_sentences = payload.daily_sentences
    db.commit()
    db.refresh(goal)
    return ApiResponse.ok(
        StudyGoalOut(
            daily_new_words=goal.daily_new_words,
            daily_review_words=goal.daily_review_words,
            daily_drill_questions=goal.daily_drill_questions,
            daily_sentences=goal.daily_sentences,
        )
    )
