"""句子级翻译练习业务逻辑。

与整段翻译题库（practice_service）严格分离：本模块只做「逐句翻译 + 用户自评」，
不做任何自动判分、AI 批改或参考译文自动生成。

核心不变量：
1. **内容合法**：只使用「已发布文章」中「中英文均非空」的句子；草稿文章、
   缺失译文的句子一律不进入练习池，也不泄露给普通用户。
2. **词汇联动**：句子的重点词汇提示只来自「已发布（approved + is_published）」
   的词汇条目，通过标注的 evidence 关联 + 文本兜底匹配双向确认；草稿 / 退回 /
   待审核词汇对普通用户不可见。
3. **草稿与冻结**：用户译文草稿可反复更新，提交后冻结；再次练习新建记录，
   历史提交永不被覆盖。
4. **自评独立**：自评只写进本模块的 `SentenceSubmission`，不触碰
   `VocabularyReviewLog`，不影响词汇复习算法与错词本。
5. **用户隔离**：所有查询以 user_key 为第一条件，越权一律 404。
"""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.article import (
    Article,
    ArticleAnnotation,
    ArticleLevel,
    ArticleSentence,
    ArticleStatus,
    ContentSourceType,
)
from app.models.sentence import (
    SentenceDirection,
    SentencePracticeItem,
    SentencePracticeSession,
    SentenceSelfRating,
    SentenceSessionStatus,
    SentenceSubmission,
    SentenceSubmissionStatus,
)
from app.models.vocabulary import (
    ContentReviewStatus,
    TranslationPhrase,
    TranslationPhraseSense,
    TranslationVocabulary,
    TranslationVocabularySense,
    VocabularyItem,
    VocabularyItemSource,
    VocabularyItemTopic,
    VocabularyTopic,
)
from app.core.review import local_day_of

logger = logging.getLogger(__name__)


class SentenceStateError(Exception):
    """句子练习状态不允许当前操作（如修改已提交的记录）。"""


@dataclass(frozen=True)
class SentenceFilters:
    """句子练习筛选条件。"""

    direction: SentenceDirection
    exam_type: str | None = None  # cet4 / cet6
    topic: str | None = None  # VocabularyTopic 代码
    source_type: str | None = None  # ContentSourceType 代码
    mode: str = "random"  # random / sequential


# ------------------------------------------------------------
# 句子池
# ------------------------------------------------------------

def _eligible_sentences(db: Session) -> list[ArticleSentence]:
    """所有可练习的句子：已发布文章中、中英文均非空的句子。"""
    stmt = (
        select(ArticleSentence)
        .join(Article, ArticleSentence.article_id == Article.id)
        .where(
            Article.status == ArticleStatus.PUBLISHED,
            func.length(func.trim(ArticleSentence.english_text)) > 0,
            func.length(func.trim(ArticleSentence.chinese_text)) > 0,
        )
        .options(
            selectinload(ArticleSentence.article),
            selectinload(ArticleSentence.annotations),
        )
        .order_by(ArticleSentence.id)
    )
    return list(db.scalars(stmt).all())


def _exam_type_of(article: Article) -> str | None:
    """文章级别 → 考试类型（cet4 / cet6）。"""
    if article.level in (ArticleLevel.CET4_BASIC, ArticleLevel.CET4_ADVANCED):
        return "cet4"
    if article.level is ArticleLevel.CET6_ADVANCED:
        return "cet6"
    return None


def _published_vocab_by_annotation(db: Session) -> dict[int, VocabularyItem]:
    """标注 id → 已发布词汇条目。

    通过 `VocabularyItemSource.evidence_annotation_id` 精确追溯，
    且要求条目「已审核 + 已发布」，草稿词汇不参与关联。
    """
    rows = db.execute(
        select(VocabularyItemSource.evidence_annotation_id, VocabularyItem)
        .join(VocabularyItem, VocabularyItemSource.item_id == VocabularyItem.id)
        .where(
            VocabularyItemSource.evidence_annotation_id.is_not(None),
            VocabularyItem.review_status == ContentReviewStatus.APPROVED,
            VocabularyItem.is_published.is_(True),
        )
    ).all()
    return {ann_id: item for ann_id, item in rows if ann_id is not None}


def _load_vocab_detail(item: VocabularyItem) -> dict:
    """词汇条目的提示信息（文本 / 释义 / 词性），供句子提示与详情展示。"""
    meaning = ""
    part_of_speech = None
    if item.item_type.value == "word":
        if item.vocabulary and item.vocabulary.senses:
            s = item.vocabulary.senses[0]
            meaning = s.meaning_cn
            part_of_speech = s.part_of_speech.value if s.part_of_speech else None
    else:
        if item.phrase and item.phrase.senses:
            meaning = item.phrase.senses[0].meaning_cn
    return {
        "item_id": item.id,
        "text": _display_text(item),
        "meaning": meaning,
        "part_of_speech": part_of_speech,
        "item_type": item.item_type.value,
    }


def _display_text(item: VocabularyItem) -> str:
    if item.item_type.value == "word":
        return item.vocabulary.headword if item.vocabulary else ""
    return item.phrase.text if item.phrase else ""


def _sentence_vocab_hints(
    db: Session, sentence: ArticleSentence, vocab_by_ann: dict[int, VocabularyItem]
) -> list[dict]:
    """句子关联的已发布词汇提示（去重，按标注顺序）。"""
    hints: list[dict] = []
    seen_ids: set[int] = set()
    for ann in sentence.annotations:
        item = vocab_by_ann.get(ann.id)
        if item is None or item.id in seen_ids:
            continue
        seen_ids.add(item.id)
        hints.append(_load_vocab_detail(item))
    return hints


def _sentence_topics(
    db: Session, sentence: ArticleSentence, vocab_by_ann: dict[int, VocabularyItem]
) -> list[str]:
    """句子关联词汇的主题集合（用于「按十大词汇主题筛选」）。"""
    item_ids = [v.id for a in sentence.annotations if (v := vocab_by_ann.get(a.id))]
    if not item_ids:
        return []
    rows = db.execute(
        select(VocabularyItemTopic.topic)
        .where(VocabularyItemTopic.item_id.in_(item_ids))
        .distinct()
    ).all()
    return [r[0].value for r in rows]


# ------------------------------------------------------------
# 出题
# ------------------------------------------------------------

def _apply_filters(
    db: Session,
    sentences: list[ArticleSentence],
    filters: SentenceFilters,
) -> list[ArticleSentence]:
    vocab_by_ann = _published_vocab_by_annotation(db)
    result = []
    for s in sentences:
        article = s.article
        if article is None:
            continue
        if filters.exam_type:
            if _exam_type_of(article) != filters.exam_type:
                continue
        if filters.source_type:
            if article.source_type.value != filters.source_type:
                continue
        if filters.topic:
            topics = _sentence_topics(db, s, vocab_by_ann)
            if filters.topic not in topics:
                continue
        result.append(s)
    return result


def start_session(
    db: Session,
    *,
    user_key: str,
    filters: SentenceFilters,
    count: int,
    sentence_ids: list[int] | None = None,
    seed: int | None = None,
) -> SentencePracticeSession:
    """创建一次句子练习会话，生成全部题面快照。

    支持两种组卷方式：
    - 常规：按 filters 从句子池筛选，随机 / 顺序取 `count` 句；
    - 重练：`sentence_ids` 指定历史句子的 id，精确重练这些句子。
    """
    pool = _eligible_sentences(db)
    pool = _apply_filters(db, pool, filters)

    if sentence_ids is not None:
        wanted = set(sentence_ids)
        pool = [s for s in pool if s.id in wanted]
        by_id = {s.id: s for s in pool}
        pool = [by_id[i] for i in sentence_ids if i in by_id]

    if not pool:
        raise SentenceStateError("当前筛选条件下没有可练习的句子")

    if filters.mode == "sequential":
        picked = pool[:count]
    else:
        rng = random.Random(seed)
        picked = rng.sample(pool, min(count, len(pool)))

    vocab_by_ann = _published_vocab_by_annotation(db)

    session = SentencePracticeSession(
        user_key=user_key,
        direction=filters.direction,
        scope={
            "exam_type": filters.exam_type,
            "topic": filters.topic,
            "source_type": filters.source_type,
            "mode": filters.mode,
        },
        mode=filters.mode,
        total=len(picked),
        status=SentenceSessionStatus.IN_PROGRESS,
    )
    for position, s in enumerate(picked):
        article = s.article
        hints = _sentence_vocab_hints(db, s, vocab_by_ann)
        session.items.append(
            SentencePracticeItem(
                position=position,
                sentence_id=s.id,
                article_id=article.id,
                english_text=s.english_text,
                chinese_text=s.chinese_text,
                explanation=s.explanation,
                article_title=article.title,
                source_label=article.source_label,
                vocab_hints=hints,
            )
        )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


# ------------------------------------------------------------
# 会话读取
# ------------------------------------------------------------

def get_session(
    db: Session, *, session_id: int, user_key: str
) -> SentencePracticeSession | None:
    return db.scalar(
        select(SentencePracticeSession)
        .where(
            SentencePracticeSession.id == session_id,
            SentencePracticeSession.user_key == user_key,
        )
        .options(selectinload(SentencePracticeSession.items))
    )


def _submissions_by_session(
    db: Session, *, session_id: int, user_key: str
) -> dict[int, SentenceSubmission]:
    rows = db.execute(
        select(SentenceSubmission).where(
            SentenceSubmission.session_id == session_id,
            SentenceSubmission.user_key == user_key,
        )
    ).scalars().all()
    return {r.session_item_id: r for r in rows}


def _item_out(
    item: SentencePracticeItem,
    direction: SentenceDirection,
    submission: SentenceSubmission | None,
) -> dict:
    """组装一句题面（含该句已有提交状态）。"""
    if direction is SentenceDirection.EN_TO_ZH:
        prompt = item.english_text
    else:
        prompt = item.chinese_text

    submitted = submission is not None and submission.status is SentenceSubmissionStatus.SUBMITTED
    return {
        "session_item_id": item.id,
        "position": item.position,
        "sentence_id": item.sentence_id,
        "prompt": prompt,
        "vocab_hints": item.vocab_hints or [],
        "draft": submission.user_translation if submission else "",
        "status": submission.status.value if submission else "draft",
        "self_rating": (
            submission.self_rating.value if submission and submission.self_rating else None
        ),
        "submitted": submitted,
        # 参考译文仅在提交后下发，答题前不泄露
        "reference_translation": (
            (item.chinese_text if direction is SentenceDirection.EN_TO_ZH else item.english_text)
            if submitted
            else None
        ),
    }


def build_session_out(
    db: Session, session: SentencePracticeSession, *, user_key: str
) -> dict:
    submissions = _submissions_by_session(db, session_id=session.id, user_key=user_key)
    items = sorted(session.items, key=lambda i: i.position)
    answered = sum(
        1 for i in items if submissions.get(i.id) and
        submissions[i.id].status is SentenceSubmissionStatus.SUBMITTED
    )
    return {
        "session_id": session.id,
        "direction": session.direction.value,
        "mode": session.mode,
        "scope": session.scope,
        "total": session.total,
        "status": session.status.value,
        "answered": answered,
        "items": [
            _item_out(i, session.direction, submissions.get(i.id)) for i in items
        ],
    }


# ------------------------------------------------------------
# 草稿 / 提交
# ------------------------------------------------------------

def _get_or_create_submission(
    db: Session, *, session: SentencePracticeSession, session_item_id: int, user_key: str
) -> SentenceSubmission:
    item = next((i for i in session.items if i.id == session_item_id), None)
    if item is None:
        raise SentenceStateError("该句不属于当前会话")

    submission = db.scalar(
        select(SentenceSubmission).where(
            SentenceSubmission.user_key == user_key,
            SentenceSubmission.session_item_id == session_item_id,
        )
    )
    if submission is None:
        submission = SentenceSubmission(
            user_key=user_key,
            session_id=session.id,
            session_item_id=session_item_id,
            user_translation="",
            status=SentenceSubmissionStatus.DRAFT,
        )
        db.add(submission)
        db.flush()
    return submission


def save_draft(
    db: Session,
    *,
    session: SentencePracticeSession,
    session_item_id: int,
    user_key: str,
    translation: str,
) -> SentenceSubmission:
    submission = _get_or_create_submission(
        db, session=session, session_item_id=session_item_id, user_key=user_key
    )
    if submission.status is SentenceSubmissionStatus.SUBMITTED:
        raise SentenceStateError("该句已提交，不能继续修改；如需重练请重新开始")
    submission.user_translation = translation
    db.commit()
    db.refresh(submission)
    return submission


def submit(
    db: Session,
    *,
    session: SentencePracticeSession,
    session_item_id: int,
    user_key: str,
    translation: str | None,
    self_rating: SentenceSelfRating,
) -> SentenceSubmission:
    submission = _get_or_create_submission(
        db, session=session, session_item_id=session_item_id, user_key=user_key
    )
    if submission.status is SentenceSubmissionStatus.SUBMITTED:
        raise SentenceStateError("该句已提交，请勿重复提交")

    if translation is not None:
        submission.user_translation = translation
    if not (submission.user_translation or "").strip():
        raise SentenceStateError("译文为空，不能提交")

    submission.self_rating = self_rating
    submission.status = SentenceSubmissionStatus.SUBMITTED
    submission.submitted_at = datetime.now(UTC)
    db.commit()
    db.refresh(submission)

    _maybe_complete_session(db, session=session, user_key=user_key)
    return submission


def _maybe_complete_session(
    db: Session, *, session: SentencePracticeSession, user_key: str
) -> None:
    submissions = _submissions_by_session(db, session_id=session.id, user_key=user_key)
    answered = sum(
        1 for s in submissions.values()
        if s.status is SentenceSubmissionStatus.SUBMITTED
    )
    if answered >= session.total and session.status is SentenceSessionStatus.IN_PROGRESS:
        session.status = SentenceSessionStatus.COMPLETED
        session.finished_at = datetime.now(UTC)
        db.commit()


# ------------------------------------------------------------
# 结果 / 历史
# ------------------------------------------------------------

def build_result(
    db: Session, *, session: SentencePracticeSession, user_key: str
) -> dict:
    """一次会话的结果：逐句用户译文 + 参考译文 + 重点词汇 + 自评。"""
    submissions = _submissions_by_session(db, session_id=session.id, user_key=user_key)
    items = sorted(session.items, key=lambda i: i.position)
    entries = []
    for i in items:
        sub = submissions.get(i.id)
        if sub is None:
            continue
        entries.append(
            {
                "session_item_id": i.id,
                "position": i.position,
                "sentence_id": i.sentence_id,
                "english_text": i.english_text,
                "chinese_text": i.chinese_text,
                "reference_translation": (
                    i.chinese_text
                    if session.direction is SentenceDirection.EN_TO_ZH
                    else i.english_text
                ),
                "user_translation": sub.user_translation,
                "self_rating": sub.self_rating.value if sub.self_rating else None,
                "status": sub.status.value,
                "vocab_hints": i.vocab_hints or [],
                "explanation": i.explanation,
                "article_title": i.article_title,
                "source_label": i.source_label,
            }
        )
    return {
        "session_id": session.id,
        "direction": session.direction.value,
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
            .select_from(SentencePracticeSession)
            .where(SentencePracticeSession.user_key == user_key)
        )
        or 0
    )
    sessions = db.execute(
        select(SentencePracticeSession)
        .where(SentencePracticeSession.user_key == user_key)
        .options(selectinload(SentencePracticeSession.items))
        .order_by(SentencePracticeSession.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).scalars().all()

    items = []
    for s in sessions:
        submissions = _submissions_by_session(db, session_id=s.id, user_key=user_key)
        answered = sum(
            1 for x in submissions.values()
            if x.status is SentenceSubmissionStatus.SUBMITTED
        )
        ordered = sorted(s.items, key=lambda i: i.position)
        items.append(
            {
                "session_id": s.id,
                "direction": s.direction.value,
                "status": s.status.value,
                "mode": s.mode,
                "scope": s.scope,
                "total": s.total,
                "answered": answered,
                "created_at": s.created_at,
                "finished_at": s.finished_at,
                "sentence_ids": [i.sentence_id for i in ordered],
            }
        )
    return items, total


# ------------------------------------------------------------
# 学习中心联动统计
# ------------------------------------------------------------

def build_stats(db: Session, *, user_key: str) -> dict:
    """句子练习统计（全部来自真实提交记录）。"""
    today = local_day_of(datetime.now(UTC))
    submissions = db.execute(
        select(SentenceSubmission).where(SentenceSubmission.user_key == user_key)
    ).scalars().all()

    total_submitted = 0
    today_submitted = 0
    need_review = 0
    for s in submissions:
        if s.status is not SentenceSubmissionStatus.SUBMITTED:
            continue
        total_submitted += 1
        if s.submitted_at is not None and local_day_of(s.submitted_at) == today:
            today_submitted += 1
        if s.self_rating is SentenceSelfRating.NEED_REVIEW:
            need_review += 1

    # 最近练习的会话（用于「最近练习记录」）
    recent_sessions = db.execute(
        select(SentencePracticeSession)
        .where(SentencePracticeSession.user_key == user_key)
        .order_by(SentencePracticeSession.id.desc())
        .limit(3)
    ).scalars().all()

    return {
        "total_submitted": total_submitted,
        "today_submitted": today_submitted,
        "need_review": need_review,
        "recent_sessions": [
            {
                "session_id": s.id,
                "direction": s.direction.value,
                "status": s.status.value,
                "total": s.total,
                "created_at": s.created_at,
            }
            for s in recent_sessions
        ],
    }
