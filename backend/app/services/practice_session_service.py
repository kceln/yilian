"""真题专项练习业务逻辑（第十六阶段）。

与单题自由练习（practice_service）严格区分：
- 本模块只做「一次组卷多题、整套连续练习、用户自评」，不做 AI 批改 / 评分 / 生成译文；
- 单题自由练习（TranslationAttempt）保持原样，两条流程互不干扰。

核心不变量：
1. **可练习题目池** = 公开题（已发布 + 授权 + 真题已核验）+ 个人真题材料
   （internal_only + 未发布）。两者都能练习，但后者只在「真题练习中心」的个人
   材料分区可见，且年份 / 场次标注「待核验」，不得当作官方真题。
2. **只追加不覆盖**：每次组卷都是新会话，重练生成独立 session_id，历史提交不冲掉。
3. **草稿可更新、提交即冻结**：题面译文草稿反复保存，提交后只读。
4. **参考译文受授权控制**：`reference_translation_authorized` 快照决定提交后是否
   下发参考译文，未授权只给说明。
5. **用户隔离**：所有查询以 user_key 为第一条件，越权 404。
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.review import local_day_of
from app.models.practice import (
    AuthorizationStatus,
    QuestionSourceType,
    TranslationQuestion,
    VerificationStatus,
)
from app.models.practice_session import (
    PracticeSelfRating,
    PracticeSession,
    PracticeSessionItem,
    PracticeSessionItemStatus,
    PracticeSessionStatus,
)


class PracticeSessionStateError(Exception):
    """专项练习状态不允许当前操作（如修改已提交的题）。"""


@dataclass(frozen=True)
class PracticeSessionFilters:
    """组卷筛选条件。"""

    exam_type: str | None = None  # cet4 / cet6
    source_type: str = "past_exam"  # past_exam / mock
    topic: str | None = None
    exam_year: int | None = None
    exam_session: str | None = None
    mode: str = "sequential"  # random / sequential


# ------------------------------------------------------------
# 题目池
# ------------------------------------------------------------

# 可练习的题目授权状态：公开的 authorized / internal_only（含个人真题材料）
# 与 practice_service.VISIBLE_AUTHORIZATIONS 保持一致。
_VISIBLE_AUTHORIZATIONS = (
    AuthorizationStatus.AUTHORIZED,
    AuthorizationStatus.INTERNAL_ONLY,
)


def _answerable_pool(db: Session) -> list[TranslationQuestion]:
    """所有可练习的题目：公开题 + 个人真题材料（internal_only + 未发布）。

    公开题要求「已发布 + 授权 + 真题已核验」；
    个人真题材料要求「internal_only + 未发布」，年份场次待核验，但仍可练习。
    """
    public = (
        TranslationQuestion.is_published.is_(True),
        TranslationQuestion.authorization_status.in_(_VISIBLE_AUTHORIZATIONS),
        TranslationQuestion.verification_status != VerificationStatus.REJECTED,
        or_(
            TranslationQuestion.source_type != QuestionSourceType.PAST_EXAM,
            TranslationQuestion.verification_status == VerificationStatus.VERIFIED,
        ),
    )
    private = (
        TranslationQuestion.authorization_status == AuthorizationStatus.INTERNAL_ONLY,
        TranslationQuestion.is_published.is_(False),
    )
    stmt = (
        select(TranslationQuestion)
        .where(or_(and_(*public), and_(*private)))
        .order_by(TranslationQuestion.id)
    )
    return list(db.scalars(stmt).all())


def _apply_filters(
    pool: list[TranslationQuestion], filters: PracticeSessionFilters
) -> list[TranslationQuestion]:
    result = []
    for q in pool:
        if filters.exam_type and q.exam_type.value != filters.exam_type:
            continue
        if filters.source_type and q.source_type.value != filters.source_type:
            continue
        if filters.topic and q.topic.value != filters.topic:
            continue
        if filters.exam_year is not None and q.exam_year != filters.exam_year:
            continue
        if filters.exam_session and q.exam_session != filters.exam_session:
            continue
        result.append(q)
    return result


# ------------------------------------------------------------
# 组卷
# ------------------------------------------------------------


def start_session(
    db: Session,
    *,
    user_key: str,
    filters: PracticeSessionFilters,
    count: int,
    question_ids: list[int] | None = None,
    seed: int | None = None,
) -> PracticeSession:
    """创建一次专项练习会话，生成全部题面快照。"""
    pool = _apply_filters(_answerable_pool(db), filters)

    if question_ids is not None:
        wanted = set(question_ids)
        by_id = {q.id: q for q in pool if q.id in wanted}
        # 只保留可练习且匹配 id 的题，不可用题不强行加入
        picked = [by_id[i] for i in question_ids if i in by_id]
    else:
        if filters.mode == "sequential":
            picked = pool[:count]
        else:
            rng = random.Random(seed)
            picked = rng.sample(pool, min(count, len(pool)))

    if not picked:
        raise PracticeSessionStateError("当前筛选条件下没有可练习的题目")

    session = PracticeSession(
        user_key=user_key,
        exam_type=filters.exam_type,
        source_type=filters.source_type,
        topic=filters.topic,
        scope={
            "exam_type": filters.exam_type,
            "source_type": filters.source_type,
            "topic": filters.topic,
            "exam_year": filters.exam_year,
            "exam_session": filters.exam_session,
            "mode": filters.mode,
        },
        mode=filters.mode,
        total=len(picked),
        status=PracticeSessionStatus.IN_PROGRESS,
    )
    for position, q in enumerate(picked):
        session.items.append(
            PracticeSessionItem(
                position=position,
                question_id=q.id,
                title=q.title,
                exam_type=q.exam_type.value,
                source_type=q.source_type.value,
                exam_year=q.exam_year,
                exam_session=q.exam_session,
                topic=q.topic.value,
                chinese_text=q.chinese_text,
                source_name=q.source_name,
                reference_translation=q.reference_translation,
                reference_translation_authorized=q.reference_translation_authorized,
            )
        )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_session(
    db: Session, *, session_id: int, user_key: str
) -> PracticeSession | None:
    return db.scalar(
        select(PracticeSession)
        .where(
            PracticeSession.id == session_id,
            PracticeSession.user_key == user_key,
        )
        .options(selectinload(PracticeSession.items))
    )


def _item_out(item: PracticeSessionItem) -> dict:
    submitted = item.status is PracticeSessionItemStatus.SUBMITTED
    reference, available, notice = _resolve_item_reference(item)
    return {
        "session_item_id": item.id,
        "position": item.position,
        "question_id": item.question_id,
        "title": item.title,
        "exam_type": item.exam_type,
        "source_type": item.source_type,
        "exam_year": item.exam_year,
        "exam_session": item.exam_session,
        "topic": item.topic,
        "chinese_text": item.chinese_text,
        "source_name": item.source_name,
        "draft": item.user_translation,
        "status": item.status.value,
        "self_rating": item.self_rating.value if item.self_rating else None,
        "submitted": submitted,
        "reference_translation": reference if submitted else None,
        "reference_available": available,
        "reference_notice": notice,
    }


def _resolve_item_reference(item: PracticeSessionItem) -> tuple[str | None, bool, str | None]:
    """按题面快照裁决参考译文是否下发（与 practice_service.resolve_reference 一致）。"""
    if not (item.reference_translation or "").strip():
        return None, False, "该题暂未提供参考译文。"
    if not item.reference_translation_authorized:
        return None, False, "参考译文尚未获得展示授权，仅提供原文练习。"
    return item.reference_translation, True, None


def build_session_out(
    db: Session, session: PracticeSession, *, user_key: str
) -> dict:
    items = sorted(session.items, key=lambda i: i.position)
    answered = sum(1 for i in items if i.status is PracticeSessionItemStatus.SUBMITTED)
    return {
        "session_id": session.id,
        "exam_type": session.exam_type,
        "source_type": session.source_type,
        "topic": session.topic,
        "scope": session.scope,
        "mode": session.mode,
        "total": session.total,
        "status": session.status.value,
        "answered": answered,
        "items": [_item_out(i) for i in items],
    }


# ------------------------------------------------------------
# 草稿 / 提交
# ------------------------------------------------------------


def _get_item(session: PracticeSession, session_item_id: int) -> PracticeSessionItem:
    item = next((i for i in session.items if i.id == session_item_id), None)
    if item is None:
        raise PracticeSessionStateError("该题不属于当前会话")
    return item


def save_draft(
    db: Session,
    *,
    session: PracticeSession,
    session_item_id: int,
    user_key: str,
    translation: str,
) -> PracticeSessionItem:
    item = _get_item(session, session_item_id)
    if item.status is PracticeSessionItemStatus.SUBMITTED:
        raise PracticeSessionStateError("该题已提交，不能继续修改；如需重练请重新开始")
    item.user_translation = translation
    db.commit()
    db.refresh(item)
    return item


def submit(
    db: Session,
    *,
    session: PracticeSession,
    session_item_id: int,
    user_key: str,
    translation: str | None,
    self_rating: PracticeSelfRating,
) -> PracticeSessionItem:
    item = _get_item(session, session_item_id)
    if item.status is PracticeSessionItemStatus.SUBMITTED:
        raise PracticeSessionStateError("该题已提交，请勿重复提交")
    if translation is not None:
        item.user_translation = translation
    if not (item.user_translation or "").strip():
        raise PracticeSessionStateError("译文为空，不能提交")
    item.self_rating = self_rating
    item.status = PracticeSessionItemStatus.SUBMITTED
    item.submitted_at = datetime.now(UTC)
    db.commit()
    db.refresh(item)
    _maybe_complete_session(db, session=session)
    return item


def _maybe_complete_session(db: Session, *, session: PracticeSession) -> None:
    answered = sum(
        1 for i in session.items if i.status is PracticeSessionItemStatus.SUBMITTED
    )
    if answered >= session.total and session.status is PracticeSessionStatus.IN_PROGRESS:
        session.status = PracticeSessionStatus.COMPLETED
        session.finished_at = datetime.now(UTC)
        db.commit()


# ------------------------------------------------------------
# 结果 / 历史
# ------------------------------------------------------------


def build_result(db: Session, *, session: PracticeSession, user_key: str) -> dict:
    items = sorted(session.items, key=lambda i: i.position)
    entries = []
    for i in items:
        if i.status is not PracticeSessionItemStatus.SUBMITTED:
            continue
        reference, available, notice = _resolve_item_reference(i)
        entries.append(
            {
                "session_item_id": i.id,
                "position": i.position,
                "question_id": i.question_id,
                "title": i.title,
                "chinese_text": i.chinese_text,
                "reference_translation": reference,
                "reference_available": available,
                "reference_notice": notice,
                "user_translation": i.user_translation,
                "self_rating": i.self_rating.value if i.self_rating else None,
                "status": i.status.value,
                "exam_type": i.exam_type,
                "source_type": i.source_type,
                "exam_year": i.exam_year,
                "exam_session": i.exam_session,
                "topic": i.topic,
                "source_name": i.source_name,
            }
        )
    return {
        "session_id": session.id,
        "exam_type": session.exam_type,
        "source_type": session.source_type,
        "status": session.status.value,
        "total": session.total,
        "answered": len(entries),
        "entries": entries,
    }


def list_sessions(
    db: Session, *, user_key: str, page: int, page_size: int
) -> tuple[list[dict], int]:
    total = int(
        db.scalar(
            select(func.count())
            .select_from(PracticeSession)
            .where(PracticeSession.user_key == user_key)
        )
        or 0
    )
    sessions = db.execute(
        select(PracticeSession)
        .where(PracticeSession.user_key == user_key)
        .options(selectinload(PracticeSession.items))
        .order_by(PracticeSession.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()

    items = []
    for s in sessions:
        ordered = sorted(s.items, key=lambda i: i.position)
        answered = sum(
            1 for i in ordered if i.status is PracticeSessionItemStatus.SUBMITTED
        )
        items.append(
            {
                "session_id": s.id,
                "exam_type": s.exam_type,
                "source_type": s.source_type,
                "topic": s.topic,
                "scope": s.scope,
                "mode": s.mode,
                "total": s.total,
                "answered": answered,
                "status": s.status.value,
                "created_at": s.created_at,
                "finished_at": s.finished_at,
                "question_ids": [i.question_id for i in ordered],
            }
        )
    return items, total


# ------------------------------------------------------------
# 学习中心联动统计
# ------------------------------------------------------------


def build_stats(db: Session, *, user_key: str) -> dict:
    """真题 / 模拟题专项练习统计，全部来自真实提交记录。"""
    today = local_day_of(datetime.now(UTC))
    items = db.execute(
        select(PracticeSessionItem)
        .join(PracticeSession, PracticeSessionItem.session_id == PracticeSession.id)
        .where(PracticeSession.user_key == user_key)
        .options(selectinload(PracticeSessionItem.session))
    ).scalars().all()

    total_submitted = 0
    today_submitted = 0
    cet4_submitted = 0
    cet6_submitted = 0
    for i in items:
        if i.status is not PracticeSessionItemStatus.SUBMITTED:
            continue
        total_submitted += 1
        if i.submitted_at is not None and local_day_of(i.submitted_at) == today:
            today_submitted += 1
        if i.exam_type == "cet4":
            cet4_submitted += 1
        elif i.exam_type == "cet6":
            cet6_submitted += 1

    completed_sessions = int(
        db.scalar(
            select(func.count())
            .select_from(PracticeSession)
            .where(
                PracticeSession.user_key == user_key,
                PracticeSession.status == PracticeSessionStatus.COMPLETED,
            )
        )
        or 0
    )

    # 尚未练习的已发布真题数（公开题库里的已核验真题，不含个人待核验材料）
    unpublished_past_exam = int(
        db.scalar(
            select(func.count())
            .select_from(TranslationQuestion)
            .where(
                TranslationQuestion.is_published.is_(True),
                TranslationQuestion.authorization_status.in_(_VISIBLE_AUTHORIZATIONS),
                TranslationQuestion.verification_status != VerificationStatus.REJECTED,
                TranslationQuestion.source_type == QuestionSourceType.PAST_EXAM,
                TranslationQuestion.verification_status == VerificationStatus.VERIFIED,
            )
        )
        or 0
    )

    recent_sessions = db.execute(
        select(PracticeSession)
        .where(PracticeSession.user_key == user_key)
        .order_by(PracticeSession.id.desc())
        .limit(3)
    ).scalars().all()

    return {
        "total_submitted": total_submitted,
        "today_submitted": today_submitted,
        "cet4_submitted": cet4_submitted,
        "cet6_submitted": cet6_submitted,
        "completed_sessions": completed_sessions,
        "unpublished_past_exam": unpublished_past_exam,
        "recent_sessions": [
            {
                "session_id": s.id,
                "exam_type": s.exam_type,
                "source_type": s.source_type,
                "status": s.status.value,
                "total": s.total,
                "created_at": s.created_at,
            }
            for s in recent_sessions
        ],
    }
