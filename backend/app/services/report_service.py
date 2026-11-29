"""综合学习报告服务（第十七阶段）。

把所有学习模块的真实记录聚合成一份可追踪、可执行的学习报告。

统计口径（关键，不同模块不得混为一谈）
----------------------------------------
- **词汇学习量**：以 `VocabularyReviewLog`（只追加、幂等）为准，按
  `client_event_id` 天然去重；每答一次算一次「作答次数」，去重后的
  `item_id` 算「独立词条数」。掌握状态以 `UserVocabularyState.status`
  为准（由复习算法增量维护，非简单练习次数推断）。
- **背诵自评 vs 专项练习判分**：`grading_mode="self"` 是背诵自评（rating），
  `grading_mode="auto"` 是专项练习自动判分（is_correct）。两者同存于
  `VocabularyReviewLog`，统计时按 `grading_mode` 分流。
- **句子翻译**：以 `SentenceSubmission`（status=submitted）为准，独立表，
  不写入 `VocabularyReviewLog`，**绝不当作词汇掌握记录**。
- **真题练习**：以 `PracticeSessionItem`（status=submitted）为准，独立表。

时间与边界
----------
- 所有时间 UTC 存储；「今日 / 近 N 天」按 `Asia/Shanghai` 日历日计算。
- 「今日」= 上海日历日；「近 7 天」= 含今天在内的最近 7 个日历日。
- 日期边界统一用 `local_day_of` 归一到 `YYYY-MM-DD` 字符串后再比较。
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.review import due_before_tomorrow, local_day_of, today_str
from app.core.taxonomy import VOCABULARY_TOPIC_LABELS, VOCABULARY_TOPIC_ORDER
from app.models.practice_session import (
    PracticeSession,
    PracticeSessionItem,
    PracticeSessionItemStatus,
    PracticeSessionStatus,
)
from app.models.sentence import (
    SentencePracticeSession,
    SentenceSessionStatus,
    SentenceSubmission,
    SentenceSubmissionStatus,
)
from app.models.study import (
    GradingMode,
    MasteryStatus,
    Rating,
    StudySessionKind,
    StudySessionStatus,
    UserStudyGoal,
    UserVocabularyState,
    VocabularyReviewLog,
    VocabularyStudySession,
)
from app.models.vocabulary import (
    VocabularyItem,
    VocabularyItemTopic,
    VocabularyTopic,
)
from app.services.vocabulary_service import public_conditions

# 学习时长：系统未采集真实在线时长，故不展示、不虚构。
# 仅在有真实记录可支撑时才会填充该字段（当前一律 None）。
_HAS_DURATION_DATA = False

# 「长期未复习」判定：距上次复习超过该天数的已学习词
STALE_DAYS = 15

# 薄弱主题判定：主题内薄弱词占比达到该比例即视为薄弱主题
WEAK_TOPIC_RATIO = 0.25


def _as_utc(dt: datetime) -> datetime:
    """统一为 aware UTC（SQLite 存 naive UTC）。"""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _recent_days(n: int, *, today: str) -> set[str]:
    """含今天在内的最近 n 个日历日字符串集合。"""
    y, m, d = (int(part) for part in today.split("-"))
    base = datetime(y, m, d, tzinfo=UTC)
    return {(base - timedelta(days=i)).date().isoformat() for i in range(n)}


# ============================================================
# 学习目标
# ============================================================

DEFAULT_GOALS = {
    "daily_new_words": 20,
    "daily_review_words": 30,
    "daily_drill_questions": 0,
    "daily_sentences": 0,
}


def get_or_create_goal(db: Session, *, user_key: str) -> UserStudyGoal:
    goal = db.get(UserStudyGoal, user_key)
    if goal is None:
        goal = UserStudyGoal(user_key=user_key, **DEFAULT_GOALS)
        db.add(goal)
        db.flush()
    return goal


# ============================================================
# 词汇复习日志聚合（核心数据源）
# ============================================================


def _review_logs(db: Session, *, user_key: str) -> list[VocabularyReviewLog]:
    return db.execute(
        select(VocabularyReviewLog).where(VocabularyReviewLog.user_key == user_key)
    ).scalars().all()


def _vocab_states(db: Session, *, user_key: str) -> list[UserVocabularyState]:
    return db.execute(
        select(UserVocabularyState).where(UserVocabularyState.user_key == user_key)
    ).scalars().all()


def _published_item_ids(db: Session) -> set[int]:
    return set(db.scalars(select(VocabularyItem.id).where(*public_conditions())).all())


def _item_topics_map(db: Session) -> dict[int, list[VocabularyTopic]]:
    rows = db.execute(select(VocabularyItemTopic)).scalars().all()
    result: dict[int, list[VocabularyTopic]] = {}
    for r in rows:
        result.setdefault(r.item_id, []).append(r.topic)
    return result


# ============================================================
# 词汇掌握统计（基于复习算法状态行，非练习次数推断）
# ============================================================


def _mastery_counts(states: list[UserVocabularyState], published_ids: set[int]) -> dict:
    """按掌握状态统计「已发布词条」数量。

    只统计仍处于已发布词库中的词条（草稿 / 下架不进入学习内容统计）。
    返回五种状态的数量，外加累计学习词数、待复习词数、错词数。
    """
    counts = {
        "new": 0,
        "learning": 0,
        "unfamiliar": 0,
        "familiar": 0,
        "mastered": 0,
        "total_learned": 0,
        "review_due": 0,
        "wrong": 0,
    }
    today = today_str()
    for s in states:
        if s.item_id not in published_ids:
            continue
        if s.status is MasteryStatus.NEW:
            counts["new"] += 1
        elif s.status is MasteryStatus.LEARNING:
            counts["learning"] += 1
            counts["total_learned"] += 1
        elif s.status is MasteryStatus.UNFAMILIAR:
            counts["unfamiliar"] += 1
            counts["total_learned"] += 1
        elif s.status is MasteryStatus.FAMILIAR:
            counts["familiar"] += 1
            counts["total_learned"] += 1
        elif s.status is MasteryStatus.MASTERED:
            counts["mastered"] += 1
            counts["total_learned"] += 1

        # 待复习：非新词且已到期
        if (
            s.status is not MasteryStatus.NEW
            and due_before_tomorrow(s.due_at, today=today)
        ):
            counts["review_due"] += 1
        # 错词：仍在错词本中的词（wrong_count > 0）
        if s.wrong_count > 0:
            counts["wrong"] += 1
    return counts


# ============================================================
# 主题分析（词汇分析重点）
# ============================================================


def _topic_analysis(
    db: Session,
    *,
    user_key: str,
    published_ids: set[int],
) -> list[dict]:
    """十大主题的学习情况：每主题的已掌握 / 基本掌握 / 待复习 / 薄弱词数。

    薄弱词判定复用 `weakness_service` 的识别结果（真实记录加权，非推断）。
    """
    from app.services import weakness_service

    topics_map = _item_topics_map(db)
    states = _vocab_states(db, user_key=user_key)
    state_by_item = {s.item_id: s for s in states if s.item_id in published_ids}
    weak_ids = set(weakness_service.weakness_item_ids(db, user_key=user_key))

    today = today_str()
    # 每个主题统计已发布词条中「该用户已学习」的词数
    result: list[dict] = []
    for topic in VOCABULARY_TOPIC_ORDER:
        # 该主题下已发布词条
        item_ids = [
            iid
            for iid, topics in topics_map.items()
            if topic in topics and iid in published_ids
        ]
        mastered = 0
        familiar = 0
        review_due = 0
        weak = 0
        learned = 0
        for iid in item_ids:
            s = state_by_item.get(iid)
            if s is None:
                continue
            learned += 1
            if s.status is MasteryStatus.MASTERED:
                mastered += 1
            elif s.status is MasteryStatus.FAMILIAR:
                familiar += 1
            if (
                s.status is not MasteryStatus.NEW
                and due_before_tomorrow(s.due_at, today=today)
            ):
                review_due += 1
            if iid in weak_ids:
                weak += 1

        result.append(
            {
                "topic": topic.value,
                "label": VOCABULARY_TOPIC_LABELS[topic],
                "total": len(item_ids),
                "learned": learned,
                "mastered": mastered,
                "familiar": familiar,
                "review_due": review_due,
                "weak": weak,
                "is_weak_topic": (
                    weak >= max(1, round(learned * WEAK_TOPIC_RATIO)) if learned else False
                ),
            }
        )
    return result


# ============================================================
# 近期表现：错误较多 / 长期未复习
# ============================================================


def _recent_wrong_items(
    db: Session, *, user_key: str, limit: int = 10
) -> list[dict]:
    """近期错误较多的词（近 30 天答错次数降序）。"""
    cutoff = datetime.now(UTC) - timedelta(days=30)
    logs = _review_logs(db, user_key=user_key)
    wrong_counter: dict[int, int] = {}
    for log in logs:
        if log.created_at is None or _as_utc(log.created_at) < cutoff:
            continue
        is_wrong = (
            (log.grading_mode is GradingMode.AUTO and log.is_correct is False)
            or (log.grading_mode is GradingMode.SELF and log.rating is Rating.FORGOT)
        )
        if is_wrong:
            wrong_counter[log.item_id] = wrong_counter.get(log.item_id, 0) + 1

    published_ids = _published_item_ids(db)
    items = [
        {"item_id": iid, "wrong_times": n}
        for iid, n in sorted(
            wrong_counter.items(), key=lambda kv: (-kv[1], kv[0])
        )
        if iid in published_ids
    ][:limit]

    # 补展示字段
    display = _display_map(db, [i["item_id"] for i in items])
    for i in items:
        i["display_text"] = display.get(i["item_id"], "")
    return items


def _stale_items(db: Session, *, user_key: str, limit: int = 10) -> list[dict]:
    """长期未复习的词：已学习、非已掌握、距上次复习超过 STALE_DAYS 天。"""
    cutoff = datetime.now(UTC) - timedelta(days=STALE_DAYS)
    states = _vocab_states(db, user_key=user_key)
    published_ids = _published_item_ids(db)

    result: list[dict] = []
    for s in states:
        if s.item_id not in published_ids:
            continue
        if s.status in (MasteryStatus.NEW, MasteryStatus.MASTERED):
            continue
        last = s.last_reviewed_at or s.first_seen_at
        if last is None or _as_utc(last) >= cutoff:
            continue
        result.append(
            {
                "item_id": s.item_id,
                "status": s.status.value,
                "last_reviewed_at": last,
                "days_since": (datetime.now(UTC) - _as_utc(last)).days,
            }
        )
    result.sort(key=lambda x: -x["days_since"])
    result = result[:limit]

    display = _display_map(db, [i["item_id"] for i in result])
    for i in result:
        i["display_text"] = display.get(i["item_id"], "")
    return result


def _display_map(db: Session, item_ids: list[int]) -> dict[int, str]:
    if not item_ids:
        return {}
    items = db.execute(
        select(VocabularyItem).where(VocabularyItem.id.in_(item_ids))
    ).scalars().all()
    result: dict[int, str] = {}
    for item in items:
        if item.item_type.value == "word":
            text = item.vocabulary.headword if item.vocabulary else ""
        else:
            text = item.phrase.text if item.phrase else ""
        result[item.id] = text
    return result


# ============================================================
# 趋势数据（供 ECharts）
# ============================================================


def _daily_trend(db: Session, *, user_key: str, days: int) -> list[dict]:
    """近 N 天每日学习量（分模块），无记录的天为 0。"""
    today = today_str()
    day_set = _recent_days(days, today=today)
    ordered_days = sorted(day_set)

    logs = _review_logs(db, user_key=user_key)
    sentences = db.execute(
        select(SentenceSubmission).where(
            SentenceSubmission.user_key == user_key,
            SentenceSubmission.status == SentenceSubmissionStatus.SUBMITTED,
        )
    ).scalars().all()
    practice_items = _practice_submissions(db, user_key=user_key)

    buckets: dict[str, dict] = {d: {
        "date": d,
        "recite": 0,   # 背诵作答次数
        "drill": 0,    # 专项练习答题次数
        "sentence": 0,  # 句子提交数
        "practice": 0,  # 真题提交数
    } for d in ordered_days}

    for log in logs:
        d = local_day_of(log.created_at)
        if d not in buckets:
            continue
        if log.grading_mode is GradingMode.AUTO:
            buckets[d]["drill"] += 1
        elif log.grading_mode is GradingMode.SELF:
            buckets[d]["recite"] += 1

    for s in sentences:
        if s.submitted_at is None:
            continue
        d = local_day_of(s.submitted_at)
        if d in buckets:
            buckets[d]["sentence"] += 1

    for i in practice_items:
        if i.submitted_at is None:
            continue
        d = local_day_of(i.submitted_at)
        if d in buckets:
            buckets[d]["practice"] += 1

    return [buckets[d] for d in ordered_days]


def _mastery_trend(db: Session, *, user_key: str, days: int) -> list[dict]:
    """词汇掌握数量变化（近 N 天每日累计掌握词数，按 mastered_at 累积）。"""
    today = today_str()
    day_set = _recent_days(days, today=today)
    ordered_days = sorted(day_set)

    states = _vocab_states(db, user_key=user_key)
    published_ids = _published_item_ids(db)

    # 每个已掌握词的 mastered_at 日期
    mastered_by_day: dict[str, int] = {d: 0 for d in ordered_days}
    for s in states:
        if s.item_id not in published_ids:
            continue
        if s.status is not MasteryStatus.MASTERED:
            continue
        # mastered_at 可能为空（如手动标记）；退化为 first_seen_at
        anchor = s.mastered_at or s.first_seen_at
        if anchor is None:
            continue
        d = local_day_of(anchor)
        if d in mastered_by_day:
            mastered_by_day[d] += 1

    # 累积：截至每天的总掌握数 = 当天之前所有新增掌握之和
    result: list[dict] = []
    running = 0
    for d in ordered_days:
        running += mastered_by_day[d]
        result.append({"date": d, "mastered": running})
    return result


# ============================================================
# 今日任务（规则化建议，非 AI）
# ============================================================


def _today_tasks(
    db: Session,
    *,
    user_key: str,
    goal: UserStudyGoal,
) -> list[dict]:
    """生成规则化今日建议任务，纯规则，不做 AI。

    规则优先级：到期复习 > 错词 > 薄弱主题 > 长期未复习 > 新词。
    已掌握词汇不重复安排。任务只做「建议」，不强制完成。
    """
    from app.services import weakness_service

    today = today_str()
    states = _vocab_states(db, user_key=user_key)
    published_ids = _published_item_ids(db)
    weak_ids = set(weakness_service.weakness_item_ids(db, user_key=user_key))

    tasks: list[dict] = []

    # 1. 到期复习
    due_ids = [
        s.item_id
        for s in states
        if s.item_id in published_ids
        and s.status not in (MasteryStatus.NEW, MasteryStatus.MASTERED)
        and due_before_tomorrow(s.due_at, today=today)
    ]
    if due_ids:
        tasks.append(
            {
                "kind": "review_due",
                "title": "到期词汇复习",
                "count": len(due_ids),
                "route": "/review",
                "description": f"有 {len(due_ids)} 个词已到复习时间",
            }
        )

    # 2. 错词优先
    wrong_ids = [
        s.item_id
        for s in states
        if s.item_id in published_ids and s.wrong_count > 0
    ]
    if wrong_ids:
        tasks.append(
            {
                "kind": "wrong_book",
                "title": "错词强化",
                "count": len(wrong_ids),
                "route": "/wrongbook",
                "description": f"有 {len(wrong_ids)} 个错词待强化",
            }
        )

    # 3. 薄弱词汇
    if weak_ids:
        tasks.append(
            {
                "kind": "weakness",
                "title": "薄弱词汇专项",
                "count": len(weak_ids),
                "route": "/weakness",
                "description": f"有 {len(weak_ids)} 个薄弱词汇",
            }
        )

    # 4. 长期未复习
    stale = _stale_items(db, user_key=user_key, limit=100)
    if stale:
        tasks.append(
            {
                "kind": "stale_review",
                "title": "长期未复习",
                "count": len(stale),
                "route": "/review",
                "description": f"有 {len(stale)} 个词超过 {STALE_DAYS} 天未复习",
            }
        )

    # 5. 每日目标对照（新词 / 练习 / 句子），仅当用户设了目标
    today_logs = [l for l in _review_logs(db, user_key=user_key)
                  if local_day_of(l.created_at) == today]
    new_learned = len({l.item_id for l in today_logs if l.grading_mode is GradingMode.SELF})
    if goal.daily_new_words > 0 and new_learned < goal.daily_new_words:
        tasks.append(
            {
                "kind": "new_words",
                "title": "新词背诵",
                "count": goal.daily_new_words - new_learned,
                "route": "/recite",
                "description": f"今日已背 {new_learned} / 目标 {goal.daily_new_words}",
            }
        )
    if goal.daily_drill_questions > 0:
        drill_today = sum(1 for l in today_logs if l.grading_mode is GradingMode.AUTO)
        if drill_today < goal.daily_drill_questions:
            tasks.append(
                {
                    "kind": "drill",
                    "title": "专项练习",
                    "count": goal.daily_drill_questions - drill_today,
                    "route": "/drill",
                    "description": f"今日已练 {drill_today} / 目标 {goal.daily_drill_questions}",
                }
            )

    return tasks


# ============================================================
# 综合报告聚合
# ============================================================


def _practice_submissions(db: Session, *, user_key: str) -> list[PracticeSessionItem]:
    """该用户所有已提交的真题练习条目。"""
    return db.execute(
        select(PracticeSessionItem)
        .join(PracticeSession, PracticeSession.id == PracticeSessionItem.session_id)
        .where(
            PracticeSession.user_key == user_key,
            PracticeSessionItem.status == PracticeSessionItemStatus.SUBMITTED,
        )
    ).scalars().all()


def _module_totals(db: Session, *, user_key: str) -> dict:
    """各模块累计量（分口径）。"""
    logs = _review_logs(db, user_key=user_key)
    states = _vocab_states(db, user_key=user_key)
    published_ids = _published_item_ids(db)

    # 词汇：累计学习词数（去重 item_id）、累计作答次数
    learned_ids = {l.item_id for l in logs if l.item_id in published_ids}
    recite_answers = sum(1 for l in logs if l.grading_mode is GradingMode.SELF)
    drill_answers = sum(1 for l in logs if l.grading_mode is GradingMode.AUTO)
    drill_correct = sum(
        1 for l in logs
        if l.grading_mode is GradingMode.AUTO and l.is_correct is True
    )
    drill_accuracy = round(drill_correct / drill_answers * 100) if drill_answers else None

    # 句子翻译累计
    sentences = db.execute(
        select(SentenceSubmission).where(
            SentenceSubmission.user_key == user_key,
            SentenceSubmission.status == SentenceSubmissionStatus.SUBMITTED,
        )
    ).scalars().all()
    sentence_total = len(sentences)

    # 真题练习累计
    practice_items = _practice_submissions(db, user_key=user_key)
    practice_total = len(practice_items)

    # 已完成练习次数（专项 + 真题 + 句子 的已完成会话数）
    drill_sessions_done = int(
        db.scalar(
            select(func.count()).select_from(VocabularyStudySession).where(
                VocabularyStudySession.user_key == user_key,
                VocabularyStudySession.kind == StudySessionKind.DRILL,
                VocabularyStudySession.status == StudySessionStatus.COMPLETED,
            )
        )
        or 0
    )
    sentence_sessions_done = int(
        db.scalar(
            select(func.count()).select_from(SentencePracticeSession).where(
                SentencePracticeSession.user_key == user_key,
                SentencePracticeSession.status == SentenceSessionStatus.COMPLETED,
            )
        )
        or 0
    )
    practice_sessions_done = int(
        db.scalar(
            select(func.count()).select_from(PracticeSession).where(
                PracticeSession.user_key == user_key,
                PracticeSession.status == PracticeSessionStatus.COMPLETED,
            )
        )
        or 0
    )

    return {
        "learned_words": len(learned_ids),
        "recite_answers": recite_answers,
        "drill_answers": drill_answers,
        "drill_correct": drill_correct,
        "drill_accuracy": drill_accuracy,
        "sentence_total": sentence_total,
        "practice_total": practice_total,
        "completed_sessions": drill_sessions_done + sentence_sessions_done + practice_sessions_done,
    }


def build_report(
    db: Session,
    *,
    user_key: str,
    range_key: str = "all",
) -> dict:
    """构建综合学习报告。

    range_key: today / 7d / 30d / all
    """
    today = today_str()
    goal = get_or_create_goal(db, user_key=user_key)
    published_ids = _published_item_ids(db)
    states = _vocab_states(db, user_key=user_key)
    logs = _review_logs(db, user_key=user_key)

    # 时间范围过滤
    if range_key == "today":
        days = 1
    elif range_key == "7d":
        days = 7
    elif range_key == "30d":
        days = 30
    else:
        days = 0  # 累计：不过滤

    day_set = _recent_days(days, today=today) if days else None

    def in_range(dt: datetime) -> bool:
        if day_set is None:
            return True
        return local_day_of(dt) in day_set

    # 范围内词汇作答
    range_logs = [l for l in logs if l.created_at and in_range(l.created_at)]
    range_recite = sum(1 for l in range_logs if l.grading_mode is GradingMode.SELF)
    range_drill = sum(1 for l in range_logs if l.grading_mode is GradingMode.AUTO)
    range_drill_correct = sum(
        1 for l in range_logs
        if l.grading_mode is GradingMode.AUTO and l.is_correct is True
    )
    range_new_words = len({l.item_id for l in range_logs if l.grading_mode is GradingMode.SELF})

    # 范围内句子
    sentences = db.execute(
        select(SentenceSubmission).where(
            SentenceSubmission.user_key == user_key,
            SentenceSubmission.status == SentenceSubmissionStatus.SUBMITTED,
        )
    ).scalars().all()
    range_sentence = sum(
        1 for s in sentences if s.submitted_at and in_range(s.submitted_at)
    )

    # 范围内真题
    practice_items = _practice_submissions(db, user_key=user_key)
    range_practice = sum(
        1 for i in practice_items if i.submitted_at and in_range(i.submitted_at)
    )

    # 掌握统计（累计口径，与范围无关）
    mastery = _mastery_counts(states, published_ids)

    # 累计模块总量
    totals = _module_totals(db, user_key=user_key)

    # 主题分析
    topics = _topic_analysis(db, user_key=user_key, published_ids=published_ids)
    weak_topics = [t for t in topics if t["is_weak_topic"]]

    # 今日任务
    tasks = _today_tasks(db, user_key=user_key, goal=goal)

    # 目标对照（今日实际）
    # 背诵「新词」= 今日首次接触（first_seen_at 为今天）的去重词数；
    # 背诵「复习」= 今日背诵作答中去重词数里非首次接触的部分。
    today_self_item_ids = {
        l.item_id for l in logs
        if l.grading_mode is GradingMode.SELF and local_day_of(l.created_at) == today
    }
    first_seen_today = {
        s.item_id for s in states
        if local_day_of(s.first_seen_at) == today
    }
    goal_progress = {
        "new_words_done": len(today_self_item_ids & first_seen_today),
        "review_done": len(today_self_item_ids - first_seen_today),
        "drill_done": sum(
            1 for l in logs
            if l.grading_mode is GradingMode.AUTO and local_day_of(l.created_at) == today
        ),
        "sentence_done": sum(
            1 for s in sentences
            if s.submitted_at and local_day_of(s.submitted_at) == today
        ),
        "practice_done": sum(
            1 for i in practice_items
            if i.submitted_at and local_day_of(i.submitted_at) == today
        ),
    }

    # 趋势
    trend_days = 30 if range_key in ("30d", "all") else (7 if range_key == "7d" else 1)
    daily_trend = _daily_trend(db, user_key=user_key, days=trend_days)
    mastery_trend = _mastery_trend(db, user_key=user_key, days=30)

    return {
        "range": range_key,
        "today": today,
        "timezone": "Asia/Shanghai",
        "has_duration_data": _HAS_DURATION_DATA,
        "daily_duration_minutes": None,  # 无真实时长数据，不虚构
        "counts": {
            # 词汇掌握（累计）
            "learned_words": mastery["total_learned"],
            "mastered_words": mastery["mastered"],
            "familiar_words": mastery["familiar"],
            "learning_words": mastery["learning"],
            "unfamiliar_words": mastery["unfamiliar"],
            "review_due": mastery["review_due"],
            "wrong_words": mastery["wrong"],
            # 模块量（范围内）
            "new_words_range": range_new_words,
            "recite_range": range_recite,
            "drill_range": range_drill,
            "sentence_range": range_sentence,
            "practice_range": range_practice,
            # 模块累计
            "drill_answers_total": totals["drill_answers"],
            "drill_correct_total": totals["drill_correct"],
            "drill_accuracy": totals["drill_accuracy"],
            "sentence_total": totals["sentence_total"],
            "practice_total": totals["practice_total"],
            "completed_sessions": totals["completed_sessions"],
        },
        "topics": topics,
        "weak_topics": weak_topics,
        "recent_wrong_items": _recent_wrong_items(db, user_key=user_key),
        "stale_items": _stale_items(db, user_key=user_key),
        "daily_trend": daily_trend,
        "mastery_trend": mastery_trend,
        "tasks": tasks,
        "goals": {
            "daily_new_words": goal.daily_new_words,
            "daily_review_words": goal.daily_review_words,
            "daily_drill_questions": goal.daily_drill_questions,
            "daily_sentences": goal.daily_sentences,
        },
        "goal_progress": goal_progress,
    }
