"""学习与复习业务逻辑（需要 X-Client-Id）。

核心不变量：
1. **用户隔离**：所有查询都以 `user_key` 为第一过滤条件，读别人的记录一律 404。
2. **只追加、可重放**：每次作答写一行日志；`(user_key, client_event_id)` 唯一，
   重发同一事件返回第一次的结果，不重复计算。
3. **状态行是日志的计算结果**：`UserVocabularyState` 由复习算法（app.core.review）
   每次作答增量更新；掌握状态由「最近表现 + 档位」共同决定。
4. **同一天只推进一次档位**，`last_advanced_on` 记录当地日期。
5. **时区一致**：所有时间以 UTC 存储与比较，「今天」按 Asia/Shanghai 日历日。
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.review import (
    ALGORITHM_VERSION,
    MASTERED_STEP,
    apply_rating,
    due_before_tomorrow,
    interval_days,
    local_day_of,
    today_str,
)
from app.models.practice import ExamType
from app.models.study import (
    MasteryStatus,
    Rating,
    StudyEventType,
    StudySessionItemStatus,
    StudySessionKind,
    StudySessionStatus,
    UserStudySettings,
    UserVocabularyState,
    VocabularyReviewLog,
    VocabularyStudySession,
    VocabularyStudySessionItem,
)
from app.models.vocabulary import (
    ContentReviewStatus,
    TranslationPhrase,
    TranslationPhraseHead,
    TranslationPhraseSense,
    TranslationVocabulary,
    VocabularyItem,
    VocabularyItemExamType,
    VocabularyItemTopic,
    VocabularyTopic,
)
from app.schemas.study import (
    AnswerOut,
    ItemStateOut,
    RecitePrompt,
    SessionProgress,
    SessionResultOut,
    SessionStartOut,
    SessionSummary,
    StudyOverview,
    StudyOverviewCounts,
    StudySettingsOut,
    VocabularyListBucket,
    WrongBookItem,
)
from app.services.vocabulary_service import public_conditions

logger = logging.getLogger(__name__)

DEFAULT_DAILY_NEW = 20

# 背诵时对「新词」自评不认识，不记错、不进错词本（design 6.4）
FORGOT_IS_WRONG_MIN_STEP = 1


class StudyStateError(Exception):
    """学习状态不允许当前操作（如重复提交、会话已结束）。"""


def get_or_create_settings(db: Session, *, user_key: str) -> UserStudySettings:
    settings = db.scalar(
        select(UserStudySettings).where(UserStudySettings.user_key == user_key)
    )
    if settings is None:
        settings = UserStudySettings(
            user_key=user_key,
            daily_new_limit=DEFAULT_DAILY_NEW,
            daily_review_limit=0,
        )
        db.add(settings)
        db.flush()
    return settings


def _published_pool(db: Session) -> list[VocabularyItem]:
    """已上架词汇池（词 + 词组共用），供背诵 / 列表 / 统计使用。"""
    stmt = (
        select(VocabularyItem)
        .where(*public_conditions())
        .options(
            selectinload(VocabularyItem.vocabulary).selectinload(TranslationVocabulary.senses),
            selectinload(VocabularyItem.phrase).selectinload(TranslationPhrase.senses),
            selectinload(VocabularyItem.examples),
        )
        .order_by(VocabularyItem.sort_order, VocabularyItem.id)
    )
    return list(db.scalars(stmt).all())


def _item_display(item: VocabularyItem) -> str:
    if item.item_type.value == "word":
        return item.vocabulary.headword if item.vocabulary else ""
    return item.phrase.text if item.phrase else ""


def _item_exam_types(db: Session, item_id: int) -> list[str]:
    rows = db.execute(
        select(VocabularyItemExamType.exam_type).where(
            VocabularyItemExamType.item_id == item_id
        )
    ).all()
    return [r[0].value for r in rows]


def _item_topics(db: Session, item_id: int) -> list[str]:
    rows = db.execute(
        select(VocabularyItemTopic.topic).where(VocabularyItemTopic.item_id == item_id)
    ).all()
    return [r[0].value for r in rows]


def _build_prompt(
    db: Session, session_item: VocabularyStudySessionItem, position: int
) -> RecitePrompt:
    item = session_item.item if "item" in session_item.__dict__ else None
    if item is None:
        item = db.get(VocabularyItem, session_item.item_id)
        session_item.item = item

    if item.item_type.value == "word":
        display = item.vocabulary.headword if item.vocabulary else ""
        phonetic_br = item.vocabulary.phonetic_br if item.vocabulary else None
        phonetic_us = item.vocabulary.phonetic_us if item.vocabulary else None
        senses = [
            {"pos": s.part_of_speech.value if s.part_of_speech else None, "meaning": s.meaning_cn}
            for s in (item.vocabulary.senses if item.vocabulary else [])
        ]
        example = None
        if item.examples:
            e = item.examples[0]
            example = {"en": e.english_text, "zh": e.chinese_text}
        collocations = [
            {"text": p.text}
            for p in _word_collocations(db, item.id)
        ]
    else:
        display = item.phrase.text if item.phrase else ""
        phonetic_br = None
        phonetic_us = None
        senses = [
            {"pos": None, "meaning": s.meaning_cn}
            for s in (item.phrase.senses if item.phrase else [])
        ]
        example = None
        if item.examples:
            e = item.examples[0]
            example = {"en": e.english_text, "zh": e.chinese_text}
        collocations = []

    return RecitePrompt(
        session_item_id=session_item.id,
        position=position,
        item_id=item.id,
        item_type=item.item_type.value,
        display_text=display,
        phonetic_br=phonetic_br,
        phonetic_us=phonetic_us,
        senses=senses,
        example=example,
        collocations=collocations,
        exam_types=_item_exam_types(db, item.id),
        topics=_item_topics(db, item.id),
    )


def _word_collocations(db: Session, vocab_id: int) -> list[TranslationPhrase]:
    rows = db.execute(
        select(TranslationPhrase)
        .join(TranslationPhraseHead, TranslationPhraseHead.phrase_id == TranslationPhrase.id)
        .where(TranslationPhraseHead.vocabulary_id == vocab_id)
        .order_by(TranslationPhraseHead.is_head.desc())
        .limit(5)
    ).all()
    return list(rows)


# ============================================================
# 首页聚合
# ============================================================

def build_overview(db: Session, *, user_key: str) -> StudyOverview:
    today = today_str()
    settings = get_or_create_settings(db, user_key=user_key)

    pool = _published_pool(db)
    word_count = sum(1 for i in pool if i.item_type.value == "word")
    phrase_count = sum(1 for i in pool if i.item_type.value == "phrase")

    states = db.execute(
        select(UserVocabularyState).where(UserVocabularyState.user_key == user_key)
    ).scalars().all()

    mastered_count = sum(1 for s in states if s.status is MasteryStatus.MASTERED)
    review_due = sum(
        1
        for s in states
        if s.status is not MasteryStatus.NEW and due_before_tomorrow(s.due_at, today=today)
    )
    new_learned_today = _count_new_learned_today(db, user_key, today)

    new_due = max(0, settings.daily_new_limit - new_learned_today)

    # 错词与薄弱（第十四阶段）
    wrong_stats = build_wrong_book_stats(db, user_key=user_key)
    from app.services import weakness_service

    weakness_count = len(weakness_service.weakness_item_ids(db, user_key=user_key))
    recommend_strengthen = wrong_stats["to_remaster"] + weakness_count

    return StudyOverview(
        counts=StudyOverviewCounts(
            word_count=word_count,
            phrase_count=phrase_count,
            new_due_today=new_due,
            review_due_today=review_due,
            mastered_count=mastered_count,
            wrong_today=wrong_stats["today_new"],
            weakness_count=weakness_count,
            recommend_strengthen=recommend_strengthen,
        ),
        today=today,
        timezone="Asia/Shanghai",
        daily_new_target=settings.daily_new_limit,
    )


def _count_new_learned_today(db: Session, user_key: str, today: str) -> int:
    """今天「至少答对一次」的去重词数（含新词与复习词）。"""
    known_ids: set[int] = set()
    for row in db.execute(
        select(VocabularyReviewLog).where(
            VocabularyReviewLog.user_key == user_key,
            VocabularyReviewLog.rating == Rating.KNOWN,
        )
    ).scalars():
        if local_day_of(row.created_at) == today:
            known_ids.add(row.item_id)
    return len(known_ids)


# ============================================================
# 背诵会话
# ============================================================

def _active_session(db: Session, *, user_key: str, kind: StudySessionKind, today: str):
    return db.scalar(
        select(VocabularyStudySession)
        .where(
            VocabularyStudySession.user_key == user_key,
            VocabularyStudySession.kind == kind,
            VocabularyStudySession.status == StudySessionStatus.IN_PROGRESS,
        )
        .options(selectinload(VocabularyStudySession.items))
        .order_by(VocabularyStudySession.id.desc())
        .limit(1)
    )


def _build_session(
    db: Session,
    *,
    user_key: str,
    scope: dict | None,
    count: int,
    today: str,
) -> VocabularyStudySession:
    """生成新会话：到期复习 + 新词，去重后按指定数量取。"""
    pool = _published_pool(db)

    # 范围过滤
    if scope:
        exam_type = scope.get("exam_type")
        topic = scope.get("topic")
        item_type = scope.get("item_type")
        if exam_type:
            pool = [
                i for i in pool if exam_type in _item_exam_types(db, i.id)
            ]
        if topic:
            pool = [i for i in pool if topic in _item_topics(db, i.id)]
        if item_type:
            pool = [i for i in pool if i.item_type.value == item_type]

    # 已有状态：区分到期复习与未学
    states = {
        s.item_id: s
        for s in db.execute(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == user_key,
                UserVocabularyState.item_id.in_([i.id for i in pool] or [-1]),
            )
        ).scalars()
    }

    due_review = [
        i
        for i in pool
        if i.id in states
        and states[i.id].status is not MasteryStatus.NEW
        and due_before_tomorrow(states[i.id].due_at, today=today)
    ]
    due_review.sort(key=lambda i: states[i.id].due_at)

    new_items = [
        i
        for i in pool
        if i.id not in states or states[i.id].status is MasteryStatus.NEW
    ]
    # 新词按 sort_order 稳定排序（池已排序）
    picked = due_review + new_items
    picked = picked[:count]

    session = VocabularyStudySession(
        user_key=user_key,
        kind=StudySessionKind.RECITE,
        scope=scope,
        study_date=today,
        status=StudySessionStatus.IN_PROGRESS,
        algorithm_version=ALGORITHM_VERSION,
    )
    for position, item in enumerate(picked):
        session.items.append(
            VocabularyStudySessionItem(
                position=position,
                item_id=item.id,
                attempt_no=1,
                status=StudySessionItemStatus.PENDING,
            )
        )
    db.add(session)
    db.flush()
    return session


def start_session(
    db: Session,
    *,
    user_key: str,
    scope: dict | None,
    count: int,
) -> SessionStartOut:
    today = today_str()
    settings = get_or_create_settings(db, user_key=user_key)

    session = _active_session(db, user_key=user_key, kind=StudySessionKind.RECITE, today=today)
    resumed = session is not None
    if session is None:
        session = _build_session(db, user_key=user_key, scope=scope, count=count, today=today)
        db.commit()

    # 计算进度
    items = sorted(session.items, key=lambda x: x.position)
    total = len(items)
    answered = sum(1 for i in items if i.status is StudySessionItemStatus.ANSWERED)
    correct = sum(
        1
        for i in items
        if i.status is StudySessionItemStatus.ANSWERED and (i.payload or {}).get("correct")
    )

    current = None
    for position, item in enumerate(items):
        if item.status is StudySessionItemStatus.PENDING:
            current = _build_prompt(db, item, position + 1)
            break

    new_learned_today = _count_new_learned_today(db, user_key, today)

    return SessionStartOut(
        session=SessionSummary(
            id=session.id,
            kind=session.kind,
            status=session.status,
            total=total,
            answered=answered,
            correct=correct,
        ),
        current=current,
        today_new_learned=new_learned_today,
        today_new_target=settings.daily_new_limit,
        remaining=total - answered,
        resumed=resumed,
    )


def get_session_state(db: Session, *, session_id: int, user_key: str) -> VocabularyStudySession | None:
    session = db.scalar(
        select(VocabularyStudySession)
        .where(
            VocabularyStudySession.id == session_id,
            VocabularyStudySession.user_key == user_key,
        )
        .options(selectinload(VocabularyStudySession.items))
    )
    return session


def _session_progress(session: VocabularyStudySession) -> SessionProgress:
    items = session.items
    answered = sum(1 for i in items if i.status is StudySessionItemStatus.ANSWERED)
    correct = sum(
        1 for i in items if i.status is StudySessionItemStatus.ANSWERED and (i.payload or {}).get("correct")
    )
    return SessionProgress(answered=answered, total=len(items), correct=correct)


def _item_state_out(state: UserVocabularyState) -> ItemStateOut:
    return ItemStateOut(
        status=state.status,
        step=state.step,
        interval_days=state.interval_days,
        due_at=state.due_at,
        due_date=local_day_of(state.due_at) if state.due_at else None,
        lapse_count=state.lapse_count,
        consecutive_correct=state.consecutive_correct,
    )


def _next_prompt(db: Session, session: VocabularyStudySession) -> RecitePrompt | None:
    for position, item in enumerate(sorted(session.items, key=lambda x: x.position)):
        if item.status is StudySessionItemStatus.PENDING:
            return _build_prompt(db, item, position + 1)
    return None


def submit_answer(
    db: Session,
    *,
    session: VocabularyStudySession,
    session_item_id: int,
    client_event_id: str,
    rating: Rating,
    response_ms: int | None,
) -> AnswerOut:
    """提交一题评分，应用复习算法并幂等写日志。"""
    # 幂等：同一 client_event_id 已存在，直接返回第一次结果
    existing_log = db.scalar(
        select(VocabularyReviewLog).where(
            VocabularyReviewLog.user_key == session.user_key,
            VocabularyReviewLog.client_event_id == client_event_id,
        )
    )
    if existing_log is not None:
        # 重放：返回该词当前状态（第一次提交时已落库）
        state = db.scalar(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == session.user_key,
                UserVocabularyState.item_id == existing_log.item_id,
            )
        )
        item = next((i for i in session.items if i.id == session_item_id), None)
        if item is None:
            raise StudyStateError("该题不属于当前会话")
        progress = _session_progress(session)
        return AnswerOut(
            rating=existing_log.rating or rating,
            is_correct=bool(existing_log.is_correct),
            item_state=_item_state_out(state) if state else ItemStateOut(
                status=MasteryStatus.NEW, step=0, interval_days=0, lapse_count=0, consecutive_correct=0
            ),
            progress=progress,
            finished=False,
            next=_next_prompt(db, session),
        )

    # 定位会话条目
    item = next((i for i in session.items if i.id == session_item_id), None)
    if item is None:
        raise StudyStateError("该题不属于当前会话")
    if item.status is StudySessionItemStatus.ANSWERED:
        # 已被其它标签页提交，且 client_event_id 不同 → 冲突
        raise StudyStateError("该题已作答")

    now = datetime.now(UTC)
    today = today_str(now)

    # 取或建状态行
    state = db.scalar(
        select(UserVocabularyState).where(
            UserVocabularyState.user_key == session.user_key,
            UserVocabularyState.item_id == item.item_id,
        )
    )
    if state is None:
        state = UserVocabularyState(
            user_key=session.user_key,
            item_id=item.item_id,
            status=MasteryStatus.NEW,
            step=0,
            interval_days=0,
            due_at=now,
            repetitions=0,
            correct_count=0,
            lapse_count=0,
            consecutive_correct=0,
            wrong_count=0,
            first_seen_at=now,
            algorithm_version=ALGORITHM_VERSION,
        )
        db.add(state)
        db.flush()

    step_before = state.step
    is_new = state.status is MasteryStatus.NEW

    outcome = apply_rating(
        rating=rating,
        step=state.step,
        status=state.status,
        consecutive_correct=state.consecutive_correct,
        last_advanced_on=state.last_advanced_on,
        mastered_at=state.mastered_at,
        mastery_source=state.mastery_source.value if state.mastery_source else None,
        today=today,
        now=now,
    )

    # 应用结果
    state.step = outcome.step
    state.status = outcome.status
    state.interval_days = outcome.interval_days
    state.due_at = outcome.due_at
    state.repetitions += outcome.repetitions_delta
    state.correct_count += outcome.correct_delta
    state.lapse_count += outcome.lapse_delta
    state.consecutive_correct = outcome.consecutive_correct
    state.last_advanced_on = outcome.last_advanced_on
    state.last_reviewed_at = now
    state.algorithm_version = ALGORITHM_VERSION

    is_correct = rating is Rating.KNOWN

    # 错词本：背诵时对「不是新词」的词自评「不认识」才算错
    if rating is Rating.FORGOT and not is_new:
        state.wrong_count += 1
        state.last_wrong_at = now
        if state.status is MasteryStatus.MASTERED:
            # mastered 答错已在算法里降 learning；wrong_book 重新进入
            pass
    if outcome.mastered_at is not None:
        state.mastered_at = outcome.mastered_at
        state.mastery_source = "algorithm"
    if outcome.status is MasteryStatus.MASTERED and state.wrong_count:
        state.wrong_count = 0  # 掌握后移出错词本

    # 写日志
    log = VocabularyReviewLog(
        user_key=session.user_key,
        item_id=item.item_id,
        session_item_id=item.id,
        event_type=StudyEventType.ANSWER,
        exercise_type=item.exercise_type,
        grading_mode="self",
        rating=rating,
        is_correct=is_correct,
        response_ms=response_ms,
        step_before=step_before,
        step_after=state.step,
        algorithm_version=ALGORITHM_VERSION,
        client_event_id=client_event_id,
        created_at=now,
    )
    db.add(log)

    # 标记会话条目已答
    item.status = StudySessionItemStatus.ANSWERED
    item.answered_at = now
    item.payload = {"correct": is_correct, "rating": rating.value}
    db.flush()

    progress = _session_progress(session)
    finished = progress.answered >= progress.total

    if finished:
        session.status = StudySessionStatus.COMPLETED
        session.finished_at = now
        result = _build_result(session)
    else:
        result = None

    db.commit()

    return AnswerOut(
        rating=rating,
        is_correct=is_correct,
        item_state=_item_state_out(state),
        progress=progress,
        finished=finished,
        next=None if finished else _next_prompt(db, session),
        result=result,
    )


def _build_result(session: VocabularyStudySession) -> SessionResultOut:
    ratings: dict[str, int] = {"known": 0, "fuzzy": 0, "forgot": 0}
    for i in session.items:
        r = (i.payload or {}).get("rating")
        if r in ratings:
            ratings[r] += 1
    return SessionResultOut(
        total=len(session.items),
        known=ratings["known"],
        fuzzy=ratings["fuzzy"],
        forgot=ratings["forgot"],
        study_date=session.study_date,
    )


def abandon_session(db: Session, *, session: VocabularyStudySession) -> None:
    if session.status is StudySessionStatus.IN_PROGRESS:
        session.status = StudySessionStatus.ABANDONED
        session.finished_at = datetime.now(UTC)
        db.commit()


# ============================================================
# 列表：错词本 / 待复习 / 已掌握 / 模糊
# ============================================================

def list_wrong_book(db: Session, *, user_key: str) -> list[WrongBookItem]:
    states = db.execute(
        select(UserVocabularyState)
        .where(
            UserVocabularyState.user_key == user_key,
            UserVocabularyState.wrong_count > 0,
        )
        .order_by(UserVocabularyState.last_wrong_at.desc())
    ).scalars().all()
    result: list[WrongBookItem] = []
    for s in states:
        item = db.get(VocabularyItem, s.item_id)
        if item is None:
            continue
        result.append(
            WrongBookItem(
                item_id=s.item_id,
                display_text=_item_display(item),
                item_type=item.item_type.value,
                status=s.status,
                step=s.step,
                wrong_count=s.wrong_count,
                last_wrong_at=s.last_wrong_at,
                due_at=s.due_at,
            )
        )
    return result


# ============================================================
# 错词强化中心（第十四阶段）
# ============================================================


def _wrong_book_states(db: Session, *, user_key: str) -> list[UserVocabularyState]:
    return db.execute(
        select(UserVocabularyState).where(UserVocabularyState.user_key == user_key)
    ).scalars().all()


def build_wrong_book_stats(db: Session, *, user_key: str) -> dict:
    """错词本四项统计，全部来自真实学习状态。

    - total：当前在错词本中的词数（wrong_count > 0）
    - today_new：今日新增错词（last_wrong_at 为今天）
    - to_remaster：待重新掌握（错词本中尚未掌握的词）
    - remastered：已重新掌握（曾答错、现已移出错词本的词）
    """
    today = today_str()
    states = _wrong_book_states(db, user_key=user_key)

    total = 0
    today_new = 0
    to_remaster = 0
    remastered = 0
    for s in states:
        is_wrong = s.wrong_count > 0
        has_lapsed = s.lapse_count > 0 or s.last_wrong_at is not None
        if is_wrong:
            total += 1
            if s.last_wrong_at is not None and local_day_of(s.last_wrong_at) == today:
                today_new += 1
            if s.status is not MasteryStatus.MASTERED:
                to_remaster += 1
        elif has_lapsed:
            remastered += 1

    return {
        "total": total,
        "today_new": today_new,
        "to_remaster": to_remaster,
        "remastered": remastered,
    }


def list_wrong_book_center(
    db: Session,
    *,
    user_key: str,
    topic: str | None = None,
    exam_type: str | None = None,
    item_type: str | None = None,
    sort: str = "recent",
    keyword: str | None = None,
) -> list[dict]:
    """错词强化中心列表：按主题 / 级别 / 类型筛选，按错误次数或最近错误时间排序，支持搜索词头。"""
    from app.schemas.study import WrongBookDetailItem  # 延迟导入避免循环

    states = [
        s
        for s in _wrong_book_states(db, user_key=user_key)
        if s.wrong_count > 0
    ]

    result: list[dict] = []
    for s in states:
        item = db.get(VocabularyItem, s.item_id)
        if item is None:
            continue

        # 释义
        meaning = ""
        if item.item_type.value == "word":
            if item.vocabulary and item.vocabulary.senses:
                meaning = item.vocabulary.senses[0].meaning_cn
        else:
            if item.phrase and item.phrase.senses:
                meaning = item.phrase.senses[0].meaning_cn

        exam_types = _item_exam_types(db, item.id)
        topics = _item_topics(db, item.id)

        # 筛选
        if topic and topic not in topics:
            continue
        if exam_type and exam_type not in exam_types:
            continue
        if item_type and item.item_type.value != item_type:
            continue
        if keyword:
            display = _item_display(item)
            if keyword.lower() not in display.lower():
                continue

        result.append(
            {
                "item_id": item.id,
                "display_text": _item_display(item),
                "meaning": meaning,
                "item_type": item.item_type.value,
                "status": s.status,
                "step": s.step,
                "wrong_count": s.wrong_count,
                "last_wrong_at": s.last_wrong_at,
                "due_at": s.due_at,
                "due_date": local_day_of(s.due_at) if s.due_at else None,
                "topics": topics,
                "exam_types": exam_types,
            }
        )

    # 排序
    if sort == "count":
        result.sort(key=lambda x: (-x["wrong_count"], x["item_id"]))
    else:  # recent
        result.sort(
            key=lambda x: (
                x["last_wrong_at"] is None,
                -(x["last_wrong_at"].timestamp() if x["last_wrong_at"] else 0),
            )
        )

    return result


def build_wrong_book_center(
    db: Session,
    *,
    user_key: str,
    topic: str | None = None,
    exam_type: str | None = None,
    item_type: str | None = None,
    sort: str = "recent",
    keyword: str | None = None,
) -> dict:
    """错词强化中心聚合：统计 + 筛选排序后的条目。"""
    stats = build_wrong_book_stats(db, user_key=user_key)
    items = list_wrong_book_center(
        db,
        user_key=user_key,
        topic=topic,
        exam_type=exam_type,
        item_type=item_type,
        sort=sort,
        keyword=keyword,
    )
    return {
        "stats": stats,
        "items": items,
        "total": len(items),
    }


def list_bucket(
    db: Session,
    *,
    user_key: str,
    statuses: list[MasteryStatus] | None = None,
    due_only: bool = False,
) -> list[VocabularyListBucket]:
    """待复习 / 已掌握 / 模糊等列表。"""
    stmt = select(UserVocabularyState).where(UserVocabularyState.user_key == user_key)
    if statuses is not None:
        stmt = stmt.where(UserVocabularyState.status.in_(statuses))
    states = db.execute(stmt).scalars().all()

    today = today_str()
    result: list[VocabularyListBucket] = []
    for s in states:
        if due_only and (
            s.status is MasteryStatus.NEW or not due_before_tomorrow(s.due_at, today=today)
        ):
            continue
        item = db.get(VocabularyItem, s.item_id)
        if item is None:
            continue
        result.append(
            VocabularyListBucket(
                item_id=s.item_id,
                display_text=_item_display(item),
                item_type=item.item_type.value,
                status=s.status,
                step=s.step,
                due_at=s.due_at,
                due_date=local_day_of(s.due_at) if s.due_at else None,
                wrong_count=s.wrong_count,
                last_reviewed_at=s.last_reviewed_at,
            )
        )
    return result
