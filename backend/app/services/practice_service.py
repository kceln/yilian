"""题库与练习的业务逻辑。

三条不变量在这里集中兜住：
1. **可见性**：只有已发布、授权状态允许、且（真题）已通过核验的题目才会出现在
   列表与详情里。待核验真题既进不了列表，也打不开详情。
2. **参考译文**：必须同时满足「原文可展示」与「译文单独获得授权」，否则一律
   不下发文本，只给一句说明。
3. **练习记录**：草稿只更新、提交即冻结；再次练习创建新记录，历史提交不被覆盖。
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import Select, and_, func, not_, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.practice import (
    AttemptStatus,
    AuthorizationStatus,
    ExamType,
    QuestionDifficulty,
    QuestionSourceType,
    QuestionTopic,
    TranslationAttempt,
    TranslationQuestion,
    VerificationStatus,
)
from app.schemas.practice import (
    AttemptListItem,
    AttemptOut,
    OverviewCounts,
    PracticeOverview,
    QuestionDetail,
    QuestionListItem,
)

logger = logging.getLogger(__name__)

# 允许站内展示原文的授权状态。
# - authorized：已获授权，可展示
# - internal_only：仅限本站内部学习使用，页面上必须同时给出使用范围声明
VISIBLE_AUTHORIZATIONS = (
    AuthorizationStatus.AUTHORIZED,
    AuthorizationStatus.INTERNAL_ONLY,
)


class AttemptStateError(Exception):
    """练习记录状态不允许当前操作（例如修改已提交的记录）。"""


def public_conditions() -> list:
    """题目对外可见的 SQL 条件，列表 / 详情 / 统计共用同一套。"""
    return [
        TranslationQuestion.is_published.is_(True),
        TranslationQuestion.verification_status != VerificationStatus.REJECTED,
        TranslationQuestion.authorization_status.in_(VISIBLE_AUTHORIZATIONS),
        # 真题必须核验通过；模拟题与教材练习不要求核验
        or_(
            TranslationQuestion.source_type != QuestionSourceType.PAST_EXAM,
            TranslationQuestion.verification_status == VerificationStatus.VERIFIED,
        ),
    ]


# ============================================================
# 题目查询
# ============================================================


@dataclass(frozen=True)
class QuestionFilters:
    """题目列表筛选条件。"""

    keyword: str | None = None
    exam_type: ExamType | None = None
    source_type: QuestionSourceType | None = None
    exam_year: int | None = None
    topic: QuestionTopic | None = None
    difficulty: QuestionDifficulty | None = None


def _apply_filters(stmt: Select, filters: QuestionFilters) -> Select:
    if filters.keyword:
        pattern = filters.keyword.strip()
        if pattern:
            stmt = stmt.where(
                or_(
                    TranslationQuestion.title.contains(pattern, autoescape=True),
                    TranslationQuestion.chinese_text.contains(pattern, autoescape=True),
                    TranslationQuestion.source_name.contains(pattern, autoescape=True),
                )
            )
    if filters.exam_type is not None:
        stmt = stmt.where(TranslationQuestion.exam_type == filters.exam_type)
    if filters.source_type is not None:
        stmt = stmt.where(TranslationQuestion.source_type == filters.source_type)
    if filters.exam_year is not None:
        stmt = stmt.where(TranslationQuestion.exam_year == filters.exam_year)
    if filters.topic is not None:
        stmt = stmt.where(TranslationQuestion.topic == filters.topic)
    if filters.difficulty is not None:
        stmt = stmt.where(TranslationQuestion.difficulty == filters.difficulty)
    return stmt


def list_questions(
    db: Session,
    *,
    filters: QuestionFilters,
    page: int,
    page_size: int,
) -> tuple[list[TranslationQuestion], int]:
    """返回 (当前页题目, 总条数)。"""
    base = select(TranslationQuestion).where(*public_conditions())

    count_stmt = select(func.count()).select_from(TranslationQuestion).where(
        *public_conditions()
    )
    count_stmt = _apply_filters(count_stmt, filters)
    total = int(db.scalar(count_stmt) or 0)

    stmt = _apply_filters(base, filters).order_by(
        TranslationQuestion.created_at.desc(), TranslationQuestion.id.desc()
    )
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    return list(db.scalars(stmt).all()), total


def get_question(db: Session, slug: str) -> TranslationQuestion | None:
    """按 slug 取可见题目，不可见视为不存在（不泄露存在性）。"""
    stmt = select(TranslationQuestion).where(
        TranslationQuestion.slug == slug, *public_conditions()
    )
    return db.scalars(stmt).first()


# ============================================================
# 私人材料（用户自行提供、未核验、未获权利人授权）
# ============================================================


def private_conditions() -> list:
    """私人材料的可见条件。

    与 `public_conditions` 是两条互不相交的路径，不是同一个条件的放宽版：

    - `public_conditions` 要求「已发布 + 授权 + 真题已核验」，三者缺一不可；
    - 这里要求「internal_only + 未发布」，即「允许站内使用、但不想公开」的材料。

    `is_published` 这一条不能省：`internal_only` 本身是允许站内展示的授权状态，
    已发布的教材练习也可能标 internal_only，那些题该留在公开列表里，
    不能被算进「私人材料」。

    隔离靠的是「私人材料不进入任何公开查询路径」，而不是靠状态字段碰巧不满足。
    任何公开列表、详情、统计、年份筛选都不会调用这里的条件。
    """
    return [
        TranslationQuestion.authorization_status == AuthorizationStatus.INTERNAL_ONLY,
        TranslationQuestion.is_published.is_(False),
    ]


def get_private_question(db: Session, slug: str) -> TranslationQuestion | None:
    stmt = select(TranslationQuestion).where(
        TranslationQuestion.slug == slug, *private_conditions()
    )
    return db.scalars(stmt).first()


def get_answerable_question(db: Session, slug: str) -> TranslationQuestion | None:
    """可以开始练习的题目：公开题优先，其次私人材料。

    只用于「开始练习」，不用于详情展示——否则私人题就能从公开详情接口被读到。
    """
    return get_question(db, slug) or get_private_question(db, slug)


def _private_sort_key(question: TranslationQuestion) -> tuple:
    """按考试批次倒序排列，批次内按 slug 稳定排序。

    不能直接按 `exam_session` 字符串排序：「2023年3月」的字典序大于
    「2023年12月」，月份会排反。
    """
    match = re.match(r"(\d{4})年(\d{1,2})月", question.exam_session or "")
    year = int(match.group(1)) if match else (question.exam_year or 0)
    month = int(match.group(2)) if match else 0
    return (-year, -month, question.slug)


def list_private_questions(db: Session) -> list[TranslationQuestion]:
    """全部私人材料，按批次从新到旧。数量有限，一次取完。"""
    rows = list(db.scalars(select(TranslationQuestion).where(*private_conditions())).all())
    return sorted(rows, key=_private_sort_key)


def count_by(db: Session, column) -> dict:
    """按某一列统计可见题目数量。"""
    stmt = (
        select(column, func.count())
        .select_from(TranslationQuestion)
        .where(*public_conditions())
        .group_by(column)
    )
    return {row[0]: int(row[1]) for row in db.execute(stmt)}


def available_years(db: Session) -> list[int]:
    """可筛选的年份：只有真实且已核验的真题才有年份，模拟题天然不出现。"""
    stmt = (
        select(TranslationQuestion.exam_year)
        .where(*public_conditions(), TranslationQuestion.exam_year.is_not(None))
        .distinct()
        .order_by(TranslationQuestion.exam_year.desc())
    )
    return [int(year) for year in db.scalars(stmt).all() if year is not None]


# ============================================================
# 参考译文的下发判断（唯一入口）
# ============================================================


def resolve_reference(question: TranslationQuestion) -> tuple[str | None, bool, str | None]:
    """返回 (可下发的译文, 是否可展示, 不可展示时的说明)。"""
    if question.authorization_status not in VISIBLE_AUTHORIZATIONS:
        return None, False, '该题原文尚未获得展示授权，本阶段不提供参考译文。'
    if not (question.reference_translation or '').strip():
        return None, False, '该题暂未提供参考译文。'
    if not question.reference_translation_authorized:
        return None, False, '参考译文尚未获得展示授权，仅提供原文练习。'
    return question.reference_translation, True, None


def build_question_detail(
    db: Session,
    question: TranslationQuestion,
    *,
    user_key: str,
) -> QuestionDetail:
    """组装题目详情：题目字段 + 受控的参考译文 + 我的草稿。"""
    reference, available, notice = resolve_reference(question)
    draft = get_active_draft(db, user_key=user_key, question_id=question.id)

    detail = QuestionDetail.model_validate(question)
    return detail.model_copy(
        update={
            'reference_translation': reference,
            'reference_available': available,
            'reference_notice': notice,
            'active_attempt': AttemptOut.model_validate(draft) if draft else None,
            'my_attempt_count': count_my_attempts(
                db, user_key=user_key, question_id=question.id
            ),
        }
    )


# ============================================================
# 练习记录
# ============================================================


def get_active_draft(
    db: Session, *, user_key: str, question_id: int
) -> TranslationAttempt | None:
    """取该用户在该题上最新的草稿。"""
    stmt = (
        select(TranslationAttempt)
        .where(
            TranslationAttempt.user_key == user_key,
            TranslationAttempt.question_id == question_id,
            TranslationAttempt.status == AttemptStatus.DRAFT,
        )
        .order_by(TranslationAttempt.created_at.desc(), TranslationAttempt.id.desc())
    )
    return db.scalars(stmt).first()


def count_my_attempts(db: Session, *, user_key: str, question_id: int) -> int:
    stmt = (
        select(func.count())
        .select_from(TranslationAttempt)
        .where(
            TranslationAttempt.user_key == user_key,
            TranslationAttempt.question_id == question_id,
        )
    )
    return int(db.scalar(stmt) or 0)


def start_attempt(
    db: Session,
    *,
    question: TranslationQuestion,
    user_key: str,
    answer_text: str = '',
) -> tuple[TranslationAttempt, bool]:
    """开始练习。

    已有草稿时直接复用（返回 created=False），避免反复刷新页面就生成一堆空草稿；
    已提交过的记录不受影响，用户随时可以开始新一轮练习。
    """
    draft = get_active_draft(db, user_key=user_key, question_id=question.id)
    if draft is not None:
        return draft, False

    attempt = TranslationAttempt(
        user_key=user_key,
        question_id=question.id,
        answer_text=answer_text,
        status=AttemptStatus.DRAFT,
        started_at=datetime.now(UTC),
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt, True


def save_draft(db: Session, attempt: TranslationAttempt, answer_text: str) -> TranslationAttempt:
    if attempt.status is not AttemptStatus.DRAFT:
        raise AttemptStateError('该练习已提交，不能继续修改；如需重练请重新开始')
    attempt.answer_text = answer_text
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt


def submit_attempt(
    db: Session,
    attempt: TranslationAttempt,
    *,
    answer_text: str | None = None,
) -> TranslationAttempt:
    if attempt.status is AttemptStatus.SUBMITTED:
        raise AttemptStateError('该练习已提交，请勿重复提交')
    if answer_text is not None:
        attempt.answer_text = answer_text
    if not (attempt.answer_text or '').strip():
        raise AttemptStateError('译文为空，不能提交')
    attempt.status = AttemptStatus.SUBMITTED
    attempt.submitted_at = datetime.now(UTC)
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt


def get_attempt(db: Session, *, attempt_id: int, user_key: str) -> TranslationAttempt | None:
    """只允许读自己的记录：user_key 不匹配一律视为不存在。"""
    stmt = (
        select(TranslationAttempt)
        .where(
            TranslationAttempt.id == attempt_id,
            TranslationAttempt.user_key == user_key,
        )
        .options(selectinload(TranslationAttempt.question))
    )
    return db.scalars(stmt).first()


def list_attempts(
    db: Session,
    *,
    user_key: str,
    status: AttemptStatus | None,
    page: int,
    page_size: int,
) -> tuple[list[TranslationAttempt], int]:
    conditions = [TranslationAttempt.user_key == user_key]
    if status is not None:
        conditions.append(TranslationAttempt.status == status)

    total = int(
        db.scalar(
            select(func.count()).select_from(TranslationAttempt).where(*conditions)
        )
        or 0
    )
    stmt = (
        select(TranslationAttempt)
        .where(*conditions)
        .options(selectinload(TranslationAttempt.question))
        .order_by(TranslationAttempt.created_at.desc(), TranslationAttempt.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(db.scalars(stmt).all()), total


def to_attempt_list_item(attempt: TranslationAttempt) -> AttemptListItem:
    question = attempt.question
    return AttemptListItem(
        id=attempt.id,
        question_id=attempt.question_id,
        status=attempt.status,
        answer_text=attempt.answer_text,
        started_at=attempt.started_at,
        submitted_at=attempt.submitted_at,
        created_at=attempt.created_at,
        updated_at=attempt.updated_at,
        question_slug=question.slug,
        question_title=question.title,
        exam_type=question.exam_type,
        source_type=question.source_type,
        topic=question.topic,
    )


# ============================================================
# 题库首页
# ============================================================


def build_overview(db: Session, *, user_key: str, limit: int = 4) -> PracticeOverview:
    """首页聚合：真实统计 + 最近练习 + 推荐练习，没有数据就返回空。"""
    by_source = count_by(db, TranslationQuestion.source_type)
    total = sum(by_source.values())

    # 四级 / 六级真题分别统计，首页两个入口才能各自显示真实数量
    exam_counts = dict(
        db.execute(
            select(TranslationQuestion.exam_type, func.count())
            .where(
                *public_conditions(),
                TranslationQuestion.source_type == QuestionSourceType.PAST_EXAM,
            )
            .group_by(TranslationQuestion.exam_type)
        ).all()
    )

    # 下面两个数字是「公开题库的数据健康度」：有多少真题还没核验、多少内容仅内部使用。
    # 私人材料（internal_only 且未发布）走的是另一条路径，不参与公开流程，
    # 计进来会让首页出现「33 条待核验」这种和列表对不上的数字。
    private_rows = and_(
        TranslationQuestion.authorization_status == AuthorizationStatus.INTERNAL_ONLY,
        TranslationQuestion.is_published.is_(False),
    )

    pending_verification = int(
        db.scalar(
            select(func.count())
            .select_from(TranslationQuestion)
            .where(
                TranslationQuestion.source_type == QuestionSourceType.PAST_EXAM,
                TranslationQuestion.verification_status != VerificationStatus.VERIFIED,
                not_(private_rows),
            )
        )
        or 0
    )
    internal_only = int(
        db.scalar(
            select(func.count())
            .select_from(TranslationQuestion)
            .where(
                TranslationQuestion.authorization_status
                == AuthorizationStatus.INTERNAL_ONLY,
                not_(private_rows),
            )
        )
        or 0
    )

    attempts_total = int(
        db.scalar(
            select(func.count())
            .select_from(TranslationAttempt)
            .where(TranslationAttempt.user_key == user_key)
        )
        or 0
    )
    attempts_submitted = int(
        db.scalar(
            select(func.count())
            .select_from(TranslationAttempt)
            .where(
                TranslationAttempt.user_key == user_key,
                TranslationAttempt.status == AttemptStatus.SUBMITTED,
            )
        )
        or 0
    )

    recent = list(
        db.scalars(
            select(TranslationAttempt)
            .where(TranslationAttempt.user_key == user_key)
            .options(selectinload(TranslationAttempt.question))
            .order_by(TranslationAttempt.created_at.desc(), TranslationAttempt.id.desc())
            .limit(limit)
        ).all()
    )

    return PracticeOverview(
        counts=OverviewCounts(
            total_questions=total,
            past_exam=by_source.get(QuestionSourceType.PAST_EXAM, 0),
            past_exam_cet4=int(exam_counts.get(ExamType.CET4, 0)),
            past_exam_cet6=int(exam_counts.get(ExamType.CET6, 0)),
            mock=by_source.get(QuestionSourceType.MOCK, 0),
            textbook_exercise=by_source.get(QuestionSourceType.TEXTBOOK_EXERCISE, 0),
            pending_verification=pending_verification,
            internal_only=internal_only,
            attempts_total=attempts_total,
            attempts_submitted=attempts_submitted,
        ),
        recent_attempts=[to_attempt_list_item(item) for item in recent],
        recommended=[
            QuestionListItem.model_validate(item)
            for item in _recommend(db, user_key=user_key, limit=limit)
        ],
    )


def _recommend(
    db: Session, *, user_key: str, limit: int
) -> list[TranslationQuestion]:
    """推荐：优先推没练过的题，不够就用最新题目补足。"""
    attempted = select(TranslationAttempt.question_id).where(
        TranslationAttempt.user_key == user_key
    )
    stmt = (
        select(TranslationQuestion)
        .where(*public_conditions(), TranslationQuestion.id.not_in(attempted))
        .order_by(TranslationQuestion.created_at.desc(), TranslationQuestion.id.desc())
        .limit(limit)
    )
    picked = list(db.scalars(stmt).all())
    if len(picked) >= limit:
        return picked

    picked_ids = [item.id for item in picked]
    fill_stmt = (
        select(TranslationQuestion)
        .where(*public_conditions())
        .order_by(TranslationQuestion.created_at.desc(), TranslationQuestion.id.desc())
        .limit(limit * 2)
    )
    for item in db.scalars(fill_stmt).all():
        if len(picked) >= limit:
            break
        if item.id not in picked_ids:
            picked.append(item)
            picked_ids.append(item.id)
    return picked
