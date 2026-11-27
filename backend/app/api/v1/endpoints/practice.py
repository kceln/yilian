"""题库与练习接口。

统一约定：
- 题目相关接口只返回「可见题目」，待核验真题、未授权内容一律当作不存在；
- 参考译文由 `resolve_reference()` 统一裁决，接口层不做第二套判断；
- 练习记录只能读自己的（按 X-Client-Id 区分），越权访问返回 404 而不是 403。
"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_user_key
from app.core.response import ApiResponse
from app.core.taxonomy import (
    DIFFICULTY_ORDER,
    EXAM_TYPE_LABELS,
    EXAM_TYPE_ORDER,
    QUESTION_DIFFICULTY_LABELS,
    QUESTION_SOURCE_LABELS,
    QUESTION_SOURCE_ORDER,
    TOPIC_LABELS,
    TOPIC_ORDER,
)
from app.db.session import get_db
from app.models.practice import (
    AttemptStatus,
    ExamType,
    QuestionDifficulty,
    QuestionSourceType,
    QuestionTopic,
    TranslationQuestion,
)
from app.schemas.common import PageData
from app.schemas.practice import (
    AttemptCreate,
    AttemptDetail,
    AttemptListItem,
    AttemptOut,
    AttemptSubmit,
    AttemptUpdate,
    PracticeOption,
    PracticeOverview,
    PracticeTaxonomy,
    PrivateMaterialNotice,
    PrivateQuestionDetail,
    PrivateQuestionList,
    QuestionDetail,
    QuestionListItem,
)
from app.services import practice_service as service
from app.services.practice_service import AttemptStateError, QuestionFilters

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/practice", tags=["题库与练习"])

DEFAULT_PAGE_SIZE = 8
MAX_PAGE_SIZE = 50
ATTEMPT_PAGE_SIZE = 10


def _not_found(detail: str) -> HTTPException:
    return HTTPException(status_code=404, detail=detail)


# ============================================================
# 字典
# ============================================================


@router.get(
    "/questions/taxonomy",
    response_model=ApiResponse[PracticeTaxonomy],
    summary="题库筛选字典",
)
def get_practice_taxonomy(db: Session = Depends(get_db)) -> ApiResponse[PracticeTaxonomy]:
    """返回考试类型 / 来源 / 主题 / 难度 / 年份，并附带各来源的可见题目数。

    年份只来自「真实且已核验的真题」，因此当库里没有已核验真题时，
    年份筛选会是空列表，而不是编造几个年份出来。
    """
    source_counts = service.count_by(db, TranslationQuestion.source_type)

    def option(code: str, label: str, count: int = 0) -> PracticeOption:
        return PracticeOption(code=code, label=label, count=count)

    return ApiResponse.ok(
        PracticeTaxonomy(
            exam_types=[
                option(item.value, EXAM_TYPE_LABELS[item]) for item in EXAM_TYPE_ORDER
            ],
            source_types=[
                option(
                    item.value,
                    QUESTION_SOURCE_LABELS[item],
                    source_counts.get(item, 0),
                )
                for item in QUESTION_SOURCE_ORDER
            ],
            topics=[option(item.value, TOPIC_LABELS[item]) for item in TOPIC_ORDER],
            difficulties=[
                option(item.value, QUESTION_DIFFICULTY_LABELS[item])
                for item in DIFFICULTY_ORDER
            ],
            years=service.available_years(db),
        )
    )


@router.get(
    "/questions",
    response_model=ApiResponse[PageData[QuestionListItem]],
    summary="题目列表",
)
def get_question_list(
    keyword: Annotated[str | None, Query(max_length=50, description="标题 / 原文关键词")] = None,
    exam_type: Annotated[ExamType | None, Query(description="考试类型")] = None,
    source_type: Annotated[
        QuestionSourceType | None, Query(description="题目来源")
    ] = None,
    exam_year: Annotated[int | None, Query(ge=2000, le=2100, description="真题年份")] = None,
    topic: Annotated[QuestionTopic | None, Query(description="题目主题")] = None,
    difficulty: Annotated[
        QuestionDifficulty | None, Query(description="难度等级")
    ] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = DEFAULT_PAGE_SIZE,
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[QuestionListItem]]:
    """可见题目的分页列表。待核验真题不会出现在这里。"""
    items, total = service.list_questions(
        db,
        filters=QuestionFilters(
            keyword=keyword,
            exam_type=exam_type,
            source_type=source_type,
            exam_year=exam_year,
            topic=topic,
            difficulty=difficulty,
        ),
        page=page,
        page_size=page_size,
    )
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[QuestionListItem](
            items=[QuestionListItem.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
    )


@router.get(
    "/questions/{slug}",
    response_model=ApiResponse[QuestionDetail],
    summary="题目详情（含我的草稿）",
)
def get_question_detail(
    slug: str,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[QuestionDetail]:
    """题目详情。未发布 / 待核验 / 未授权的题目统一 404。"""
    question = service.get_question(db, slug)
    if question is None:
        raise _not_found("题目不存在或尚未开放")
    return ApiResponse.ok(service.build_question_detail(db, question, user_key=user_key))


# ============================================================
# 私人材料
# ============================================================

PRIVATE_MATERIAL_NOTICE = PrivateMaterialNotice(
    heading="私人练习材料",
    paragraphs=[
        "以下题目由你自行提供，来自小红书 @雨来讲英语 的整理内容，整理者已同意你个人使用。",
        "题目原文的著作权属于命题方，整理者无权授权公开传播。因此这批题目不进入公开题库，"
        "只在这个入口可见，也不会出现在题目列表、年份筛选和统计数字里。",
        "年份与批次由整理者标注，未经官方核验，可能与真实考试批次不符，请勿当作官方真题引用。",
        "参考译文未获展示授权，提交后不会显示。想对照表达，可以在提交后使用 AI 批改，"
        "那里给出的建议译文会明确标注为 AI 生成。",
    ],
)


@router.get(
    "/private/questions",
    response_model=ApiResponse[PrivateQuestionList],
    summary="私人材料列表",
)
def list_private_materials(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PrivateQuestionList]:
    """只返回 `internal_only` 的题目。

    与公开列表是两条独立查询：这里不看发布状态、不看核验状态，
    因为私人材料本来就不满足那两个条件；公开列表也永远不会调用这里。
    """
    questions = service.list_private_questions(db)
    return ApiResponse.ok(
        PrivateQuestionList(
            notice=PRIVATE_MATERIAL_NOTICE,
            total=len(questions),
            items=[QuestionListItem.model_validate(q) for q in questions],
        )
    )


@router.get(
    "/private/questions/{slug}",
    response_model=ApiResponse[PrivateQuestionDetail],
    summary="私人材料详情（含我的草稿）",
)
def get_private_material(
    slug: str,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PrivateQuestionDetail]:
    question = service.get_private_question(db, slug)
    if question is None:
        raise _not_found("题目不存在或尚未开放")
    return ApiResponse.ok(
        PrivateQuestionDetail(
            notice=PRIVATE_MATERIAL_NOTICE,
            question=service.build_question_detail(db, question, user_key=user_key),
        )
    )


# ============================================================
# 题库首页
# ============================================================


@router.get(
    "/overview",
    response_model=ApiResponse[PracticeOverview],
    summary="题库首页统计",
)
def get_practice_overview(
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PracticeOverview]:
    """所有数字都来自数据库实时查询；没有数据就返回 0，不用演示数字填充。"""
    return ApiResponse.ok(service.build_overview(db, user_key=user_key))


# ============================================================
# 练习记录
# ============================================================


@router.post(
    "/attempts",
    response_model=ApiResponse[AttemptOut],
    summary="开始练习（创建或复用草稿）",
)
def create_attempt(
    payload: AttemptCreate,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[AttemptOut]:
    # 公开题优先；私人材料只在公开题查不到时兜底，避免私人题借公开接口被读到
    question = service.get_answerable_question(db, payload.question_slug)
    if question is None:
        raise _not_found("题目不存在或尚未开放")

    attempt, created = service.start_attempt(
        db,
        question=question,
        user_key=user_key,
        answer_text=payload.answer_text,
    )
    logger.info(
        "练习记录 %s：用户 %s 题目 %s（%s）",
        attempt.id,
        user_key[:8],
        question.slug,
        "新建" if created else "复用草稿",
    )
    return ApiResponse.ok(
        AttemptOut.model_validate(attempt),
        message="已开始练习" if created else "已恢复上次未提交的草稿",
    )


@router.put(
    "/attempts/{attempt_id}",
    response_model=ApiResponse[AttemptOut],
    summary="保存草稿",
)
def update_attempt(
    attempt_id: int,
    payload: AttemptUpdate,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[AttemptOut]:
    attempt = service.get_attempt(db, attempt_id=attempt_id, user_key=user_key)
    if attempt is None:
        raise _not_found("练习记录不存在")
    try:
        saved = service.save_draft(db, attempt, payload.answer_text)
    except AttemptStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(AttemptOut.model_validate(saved), message="草稿已保存")


@router.post(
    "/attempts/{attempt_id}/submit",
    response_model=ApiResponse[AttemptOut],
    summary="提交练习",
)
def submit_attempt(
    attempt_id: int,
    payload: AttemptSubmit | None = None,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[AttemptOut]:
    attempt = service.get_attempt(db, attempt_id=attempt_id, user_key=user_key)
    if attempt is None:
        raise _not_found("练习记录不存在")
    try:
        submitted = service.submit_attempt(
            db, attempt, answer_text=payload.answer_text if payload else None
        )
    except AttemptStateError as exc:
        # 空内容与重复提交都属于「状态不允许」，用 409 而非 422
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ApiResponse.ok(AttemptOut.model_validate(submitted), message="已提交")


@router.get(
    "/attempts",
    response_model=ApiResponse[PageData[AttemptListItem]],
    summary="我的练习记录",
)
def get_attempt_list(
    status: Annotated[AttemptStatus | None, Query(description="草稿 / 已提交")] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = ATTEMPT_PAGE_SIZE,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[PageData[AttemptListItem]]:
    items, total = service.list_attempts(
        db, user_key=user_key, status=status, page=page, page_size=page_size
    )
    pages = (total + page_size - 1) // page_size if total else 0
    return ApiResponse.ok(
        PageData[AttemptListItem](
            items=[service.to_attempt_list_item(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
    )


@router.get(
    "/attempts/{attempt_id}",
    response_model=ApiResponse[AttemptDetail],
    summary="练习记录详情",
)
def get_attempt_detail(
    attempt_id: int,
    db: Session = Depends(get_db),
    user_key: str = Depends(get_user_key),
) -> ApiResponse[AttemptDetail]:
    attempt = service.get_attempt(db, attempt_id=attempt_id, user_key=user_key)
    if attempt is None:
        raise _not_found("练习记录不存在")

    question = attempt.question
    reference, available, notice = service.resolve_reference(question)

    return ApiResponse.ok(
        AttemptDetail(
            attempt=AttemptOut.model_validate(attempt),
            question=QuestionListItem.model_validate(question),
            chinese_text=question.chinese_text,
            source_description=question.source_description,
            reference_translation=reference,
            reference_available=available,
            reference_notice=notice,
        )
    )
