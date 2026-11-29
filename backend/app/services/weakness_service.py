"""薄弱词汇识别与专项练习（第十四阶段）。

薄弱词汇完全来自**真实学习记录**，不手填、不演示数据冒充：
- 专项练习答错（`grading_mode=auto` 且 `is_correct=False`）
- 背诵自评「不认识」（`grading_mode=self` 且 `rating=forgot`）
- 背诵自评「模糊」（`rating=fuzzy`）
- 当前复习档位、是否到期、连续答错

识别规则（可测试、可解释）
----------------------------
1. **未学习的词不判定为薄弱**：没有状态行、或 `status=NEW` 的词直接排除。
2. **已掌握不无故进入**：`status=MASTERED` 排除（一旦答错会被算法降级为 learning，
   那时才重新纳入评估）。
3. **单次错误不「永久」认定**：薄弱列表是**动态重算**的结果，每次学习都会刷新；
   后续答对会推进档位、降低分数，从而离开薄弱列表。设置分数阈值避免一次轻量
   失误就被标为薄弱。

分数模型（越高越薄弱，`WEAKNESS_THRESHOLD` 为判定门槛）：
- 专项练习答错：每次 +3
- 背诵「不认识」：每次 +2
- 背诵「模糊」：每次 +1
- 近 7 天内答错：+1
- 档位低：step 0~1 → +2；step 2~3 → +1；step 4~5 → 0
- 已到期：+1

同一词条一次练习最多出一题、一次背诵最多答一次，日志只追加、幂等去重，
因此这里的次数统计天然与学习记录一致。
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.review import due_before_tomorrow, today_str
from app.models.study import (
    GradingMode,
    MasteryStatus,
    Rating,
    UserVocabularyState,
    VocabularyReviewLog,
)
from app.models.vocabulary import (
    TranslationPhrase,
    TranslationVocabulary,
    VocabularyItem,
    VocabularyItemExamType,
    VocabularyItemTopic,
)
from app.services.vocabulary_service import public_conditions

# 判定为薄弱词汇的最低分数
WEAKNESS_THRESHOLD = 4

# 各行为的权重
SCORE_DRILL_WRONG = 3
SCORE_RECITE_FORGOT = 2
SCORE_RECITE_FUZZY = 1
SCORE_RECENT_LAPSE = 1
SCORE_LOW_STEP = 2  # step 0~1
SCORE_MID_STEP = 1  # step 2~3
SCORE_DUE = 1


class WeaknessItem:
    """一个薄弱词汇的识别结果（含评分明细，便于前端展示与测试）。"""

    __slots__ = (
        "item_id",
        "score",
        "drill_wrong",
        "recite_forgot",
        "recite_fuzzy",
        "recent_lapse",
        "step",
        "status",
        "due_at",
    )

    def __init__(
        self,
        item_id: int,
        score: int,
        drill_wrong: int,
        recite_forgot: int,
        recite_fuzzy: int,
        recent_lapse: int,
        step: int,
        status: MasteryStatus,
        due_at: datetime | None,
    ):
        self.item_id = item_id
        self.score = score
        self.drill_wrong = drill_wrong
        self.recite_forgot = recite_forgot
        self.recite_fuzzy = recite_fuzzy
        self.recent_lapse = recent_lapse
        self.step = step
        self.status = status
        self.due_at = due_at


def _as_utc(dt: datetime) -> datetime:
    """SQLite 存 naive datetime（UTC），统一为 aware UTC。"""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _count_review_logs(db: Session, *, user_key: str) -> dict[int, dict]:
    """聚合用户每条词汇的真实复习日志统计。

    返回 {item_id: {drill_wrong, recite_forgot, recite_fuzzy, recent_lapse, total}}。
    """
    cutoff = datetime.now(UTC) - timedelta(days=7)
    rows = db.execute(
        select(VocabularyReviewLog).where(VocabularyReviewLog.user_key == user_key)
    ).scalars().all()

    agg: dict[int, dict] = {}
    for log in rows:
        entry = agg.setdefault(
            log.item_id,
            {
                "drill_wrong": 0,
                "recite_forgot": 0,
                "recite_fuzzy": 0,
                "recent_lapse": 0,
                "total": 0,
            },
        )
        entry["total"] += 1
        # 专项练习自动判分答错
        if log.grading_mode is GradingMode.AUTO and log.is_correct is False:
            entry["drill_wrong"] += 1
        # 背诵自评
        elif log.grading_mode is GradingMode.SELF:
            if log.rating is Rating.FORGOT:
                entry["recite_forgot"] += 1
            elif log.rating is Rating.FUZZY:
                entry["recite_fuzzy"] += 1
        # 近 7 天答错（跨两种方式）
        if log.is_correct is False or log.rating is Rating.FORGOT:
            if log.created_at is not None and _as_utc(log.created_at) >= cutoff:
                entry["recent_lapse"] += 1
    return agg


def compute_weakness(
    db: Session, *, user_key: str, limit: int | None = None
) -> list[WeaknessItem]:
    """识别薄弱词汇，按薄弱分数降序返回。

    只纳入「已学习且非已掌握」的词汇；分数未达阈值不进入。
    """
    states = db.execute(
        select(UserVocabularyState).where(UserVocabularyState.user_key == user_key)
    ).scalars().all()
    if not states:
        return []

    # 已发布且仍在词库中的 item 才纳入（草稿/下架不可见）
    published_ids = set(
        db.scalars(select(VocabularyItem.id).where(*public_conditions())).all()
    )

    logs = _count_review_logs(db, user_key=user_key)
    today = today_str()

    result: list[WeaknessItem] = []
    for s in states:
        # 未学习：从未有过任何作答记录（无状态行即已排除；有状态行但零作答且零日志的兜底）
        if s.repetitions == 0 and s.item_id not in logs:
            continue
        # 已掌握不无故进入薄弱
        if s.status is MasteryStatus.MASTERED:
            continue
        if s.item_id not in published_ids:
            continue

        agg = logs.get(s.item_id, {})
        drill_wrong = agg.get("drill_wrong", 0)
        recite_forgot = agg.get("recite_forgot", 0)
        recite_fuzzy = agg.get("recite_fuzzy", 0)
        recent_lapse = agg.get("recent_lapse", 0)

        score = 0
        score += drill_wrong * SCORE_DRILL_WRONG
        score += recite_forgot * SCORE_RECITE_FORGOT
        score += recite_fuzzy * SCORE_RECITE_FUZZY
        score += recent_lapse * SCORE_RECENT_LAPSE
        # 档位惩罚
        if s.step <= 1:
            score += SCORE_LOW_STEP
        elif s.step <= 3:
            score += SCORE_MID_STEP
        # 到期加成
        if due_before_tomorrow(s.due_at, today=today):
            score += SCORE_DUE

        if score < WEAKNESS_THRESHOLD:
            continue

        result.append(
            WeaknessItem(
                item_id=s.item_id,
                score=score,
                drill_wrong=drill_wrong,
                recite_forgot=recite_forgot,
                recite_fuzzy=recite_fuzzy,
                recent_lapse=recent_lapse,
                step=s.step,
                status=s.status,
                due_at=s.due_at,
            )
        )

    result.sort(key=lambda x: (-x.score, x.item_id))
    if limit is not None:
        result = result[:limit]
    return result


def _load_item(db: Session, item_id: int) -> VocabularyItem | None:
    return db.scalar(
        select(VocabularyItem)
        .where(VocabularyItem.id == item_id, *public_conditions())
        .options(
            selectinload(VocabularyItem.vocabulary).selectinload(TranslationVocabulary.senses),
            selectinload(VocabularyItem.phrase).selectinload(TranslationPhrase.senses),
            selectinload(VocabularyItem.examples),
        )
    )


def _item_display(item: VocabularyItem) -> str:
    from app.models.vocabulary import VocabularyItemType

    if item.item_type is VocabularyItemType.WORD:
        return item.vocabulary.headword if item.vocabulary else ""
    return item.phrase.text if item.phrase else ""


def _item_meaning(item: VocabularyItem) -> str:
    from app.models.vocabulary import VocabularyItemType

    if item.item_type is VocabularyItemType.WORD:
        senses = item.vocabulary.senses if item.vocabulary else []
    else:
        senses = item.phrase.senses if item.phrase else []
    if not senses:
        return ""
    return senses[0].meaning_cn


def list_weakness(db: Session, *, user_key: str) -> list[dict]:
    """薄弱词汇列表（含展示字段），供前端与专项练习入口使用。"""
    items = compute_weakness(db, user_key=user_key)
    result: list[dict] = []
    for w in items:
        item = _load_item(db, w.item_id)
        if item is None:
            continue
        result.append(
            {
                "item_id": w.item_id,
                "display_text": _item_display(item),
                "meaning": _item_meaning(item),
                "item_type": item.item_type.value,
                "status": w.status.value,
                "step": w.step,
                "score": w.score,
                "drill_wrong": w.drill_wrong,
                "recite_forgot": w.recite_forgot,
                "recite_fuzzy": w.recite_fuzzy,
                "recent_lapse": w.recent_lapse,
                "due_at": w.due_at,
            }
        )
    return result


def weakness_item_ids(db: Session, *, user_key: str) -> list[int]:
    """薄弱词汇的 item_id 列表（供薄弱专项练习精确组卷）。"""
    return [w.item_id for w in compute_weakness(db, user_key=user_key)]
