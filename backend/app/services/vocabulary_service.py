"""词汇库内容查询（公开接口）。

不变量：只下发「已审核（approved）+ 已发布（is_published）」的条目。
草稿、待审核、未发布、被拒的内容对普通用户一律视为不存在。
「真题出现次数」不存字段，`exam_count` 由已核验的真题锚点实时统计。
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.practice import ExamType
from app.models.study import UserVocabularyState
from app.models.vocabulary import (
    ContentReviewStatus,
    PartOfSpeech,
    TranslationPhrase,
    TranslationPhraseHead,
    TranslationPhraseSense,
    TranslationVocabulary,
    TranslationVocabularySense,
    VocabularyDifficulty,
    VocabularyItem,
    VocabularyItemExample,
    VocabularyItemExamLink,
    VocabularyItemExamType,
    VocabularyItemSource,
    VocabularyItemTopic,
    VocabularyItemType,
    VocabularySource,
    VocabularySourceKind,
    VocabularyTopic,
)
from app.schemas.vocabulary import (
    MyVocabularyState,
    VocabularyCollocationOut,
    VocabularyDetail,
    VocabularyExampleOut,
    VocabularyListItem,
    VocabularySenseOut,
)

logger = logging.getLogger(__name__)


def public_conditions() -> list:
    """词汇对普通用户可见的条件（列表 / 详情 / 统计共用）。"""
    return [
        VocabularyItem.review_status == ContentReviewStatus.APPROVED,
        VocabularyItem.is_published.is_(True),
    ]


@dataclass(frozen=True)
class VocabularyFilters:
    """词汇列表筛选条件。"""

    keyword: str | None = None
    exam_type: ExamType | None = None
    topic: VocabularyTopic | None = None
    part_of_speech: PartOfSpeech | None = None
    item_type: VocabularyItemType | None = None
    difficulty: VocabularyDifficulty | None = None


def _apply_filters(stmt: Select, filters: VocabularyFilters) -> Select:
    if filters.keyword:
        pattern = filters.keyword.strip()
        if pattern:
            # 用 EXISTS 子查询匹配词头或词组文本，避免对两个子表做隐式笛卡尔积
            from sqlalchemy import exists as _exists

            word_match = _exists(
                select(TranslationVocabulary.id).where(
                    TranslationVocabulary.id == VocabularyItem.id,
                    TranslationVocabulary.headword.contains(pattern, autoescape=True),
                )
            )
            phrase_match = _exists(
                select(TranslationPhrase.id).where(
                    TranslationPhrase.id == VocabularyItem.id,
                    TranslationPhrase.text.contains(pattern, autoescape=True),
                )
            )
            stmt = stmt.where(or_(word_match, phrase_match))
    if filters.exam_type is not None:
        stmt = stmt.where(
            VocabularyItem.id.in_(
                select(VocabularyItemExamType.item_id).where(
                    VocabularyItemExamType.exam_type == filters.exam_type
                )
            )
        )
    if filters.topic is not None:
        stmt = stmt.where(
            VocabularyItem.id.in_(
                select(VocabularyItemTopic.item_id).where(
                    VocabularyItemTopic.topic == filters.topic
                )
            )
        )
    if filters.item_type is not None:
        stmt = stmt.where(VocabularyItem.item_type == filters.item_type)
    if filters.difficulty is not None:
        stmt = stmt.where(VocabularyItem.difficulty == filters.difficulty)
    if filters.part_of_speech is not None:
        # 词性跟着释义走：只对单词有意义，按 senses 子表匹配
        stmt = stmt.where(
            VocabularyItem.id.in_(
                select(TranslationVocabularySense.vocabulary_id).where(
                    TranslationVocabularySense.part_of_speech == filters.part_of_speech
                )
            )
        )
    return stmt


def _load_item(stmt: Select) -> Select:
    """加载列表所需的关联数据。"""
    return stmt.options(
        selectinload(VocabularyItem.vocabulary).selectinload(TranslationVocabulary.senses),
        selectinload(VocabularyItem.phrase).selectinload(TranslationPhrase.senses),
        selectinload(VocabularyItem.examples),
    )


def _topic_map(db: Session, item_ids: list[int]) -> dict[int, list[VocabularyTopic]]:
    if not item_ids:
        return {}
    rows = db.execute(
        select(VocabularyItemTopic.item_id, VocabularyItemTopic.topic).where(
            VocabularyItemTopic.item_id.in_(item_ids)
        )
    ).all()
    result: dict[int, list[VocabularyTopic]] = {}
    for item_id, topic in rows:
        result.setdefault(item_id, []).append(topic)
    return result


def _exam_map(db: Session, item_ids: list[int]) -> dict[int, list[ExamType]]:
    if not item_ids:
        return {}
    rows = db.execute(
        select(VocabularyItemExamType.item_id, VocabularyItemExamType.exam_type).where(
            VocabularyItemExamType.item_id.in_(item_ids)
        )
    ).all()
    result: dict[int, list[ExamType]] = {}
    for item_id, exam_type in rows:
        result.setdefault(item_id, []).append(exam_type)
    return result


def _source_map(db: Session, item_ids: list[int]) -> dict[int, list[VocabularySourceKind]]:
    if not item_ids:
        return {}
    rows = db.execute(
        select(VocabularyItemSource.item_id, VocabularySource.kind)
        .join(VocabularySource, VocabularyItemSource.source_id == VocabularySource.id)
        .where(VocabularyItemSource.item_id.in_(item_ids))
    ).all()
    result: dict[int, list[VocabularySourceKind]] = {}
    for item_id, kind in rows:
        result.setdefault(item_id, []).append(kind)
    return result


def _exam_count_map(db: Session, item_ids: list[int]) -> dict[int, int]:
    if not item_ids:
        return {}
    rows = db.execute(
        select(VocabularyItemExamLink.item_id, func.count())
        .where(VocabularyItemExamLink.item_id.in_(item_ids))
        .group_by(VocabularyItemExamLink.item_id)
    ).all()
    return {item_id: int(count) for item_id, count in rows}


def _collocation_count_map(db: Session, vocab_ids: list[int]) -> dict[int, int]:
    if not vocab_ids:
        return {}
    rows = db.execute(
        select(TranslationPhraseHead.vocabulary_id, func.count())
        .where(TranslationPhraseHead.vocabulary_id.in_(vocab_ids))
        .group_by(TranslationPhraseHead.vocabulary_id)
    ).all()
    return {vocab_id: int(count) for vocab_id, count in rows}


def _to_list_item(
    item: VocabularyItem,
    *,
    topics: list[VocabularyTopic],
    exam_types: list[ExamType],
    source_kinds: list[VocabularySourceKind],
    exam_count: int,
    collocation_count: int,
) -> VocabularyListItem:
    if item.item_type is VocabularyItemType.WORD:
        vocab = item.vocabulary
        display_text = vocab.headword if vocab else ""
        phonetic_br = vocab.phonetic_br if vocab else None
        phonetic_us = vocab.phonetic_us if vocab else None
        senses = [
            VocabularySenseOut(
                part_of_speech=s.part_of_speech,
                meaning_cn=s.meaning_cn,
                usage_note=s.usage_note,
            )
            for s in (vocab.senses if vocab else [])
        ]
    else:
        phrase = item.phrase
        display_text = phrase.text if phrase else ""
        phonetic_br = None
        phonetic_us = None
        senses = [
            VocabularySenseOut(
                part_of_speech=None,
                meaning_cn=s.meaning_cn,
                usage_note=s.usage_note,
            )
            for s in (phrase.senses if phrase else [])
        ]

    return VocabularyListItem(
        id=item.id,
        item_type=item.item_type,
        display_text=display_text,
        phonetic_br=phonetic_br,
        phonetic_us=phonetic_us,
        senses=senses,
        difficulty=item.difficulty,
        topics=topics,
        exam_types=exam_types,
        source_kinds=source_kinds,
        example_count=len(item.examples),
        collocation_count=collocation_count,
        exam_count=exam_count,
    )


def list_vocabulary(
    db: Session,
    *,
    filters: VocabularyFilters,
    page: int,
    page_size: int,
) -> tuple[list[VocabularyListItem], int]:
    """返回 (当前页条目, 总条数)。"""
    base = select(VocabularyItem).where(*public_conditions())
    base = _load_item(base)

    count_stmt = _apply_filters(
        select(func.count()).select_from(VocabularyItem).where(*public_conditions()),
        filters,
    )
    total = int(db.scalar(count_stmt) or 0)

    stmt = _apply_filters(base, filters).order_by(
        VocabularyItem.item_type, VocabularyItem.sort_order, VocabularyItem.id
    )
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    items = list(db.scalars(stmt).all())

    if not items:
        return [], total

    ids = [i.id for i in items]
    vocab_ids = [i.id for i in items if i.item_type is VocabularyItemType.WORD]
    topics = _topic_map(db, ids)
    exams = _exam_map(db, ids)
    sources = _source_map(db, ids)
    exam_counts = _exam_count_map(db, ids)
    collocation_counts = _collocation_count_map(db, vocab_ids)

    result = [
        _to_list_item(
            i,
            topics=topics.get(i.id, []),
            exam_types=exams.get(i.id, []),
            source_kinds=sources.get(i.id, []),
            exam_count=exam_counts.get(i.id, 0),
            collocation_count=collocation_counts.get(i.id, 0),
        )
        for i in items
    ]
    return result, total


def get_vocabulary(db: Session, item_id: int) -> VocabularyItem | None:
    stmt = (
        select(VocabularyItem)
        .where(VocabularyItem.id == item_id, *public_conditions())
        .options(
            selectinload(VocabularyItem.vocabulary).selectinload(TranslationVocabulary.senses),
            selectinload(VocabularyItem.phrase).selectinload(TranslationPhrase.senses),
            selectinload(VocabularyItem.phrase).selectinload(TranslationPhrase.heads),
            selectinload(VocabularyItem.examples),
            selectinload(VocabularyItem.source_links).selectinload(VocabularyItemSource.source),
        )
    )
    return db.scalars(stmt).first()


def _collocations_for_word(db: Session, vocab_id: int) -> list[VocabularyCollocationOut]:
    """某个单词参与的词组（常见搭配），按中心词优先级排序。"""
    rows = db.execute(
        select(TranslationPhraseHead, TranslationPhrase, TranslationPhraseSense)
        .join(
            TranslationPhrase,
            TranslationPhraseHead.phrase_id == TranslationPhrase.id,
        )
        .join(
            TranslationPhraseSense,
            TranslationPhraseSense.phrase_id == TranslationPhrase.id,
        )
        .where(TranslationPhraseHead.vocabulary_id == vocab_id)
        .order_by(TranslationPhraseHead.is_head.desc(), TranslationPhraseHead.sort_order)
    ).all()

    seen: dict[int, VocabularyCollocationOut] = {}
    for head, phrase, sense in rows:
        if phrase.id in seen:
            continue
        seen[phrase.id] = VocabularyCollocationOut(
            item_id=phrase.id,
            text=phrase.text,
            phrase_type=phrase.phrase_type,
            meaning_cn=sense.meaning_cn,
        )
    return list(seen.values())


def build_detail(
    db: Session,
    item: VocabularyItem,
    *,
    user_key: str | None,
) -> VocabularyDetail:
    ids = [item.id]
    vocab_ids = [item.id] if item.item_type is VocabularyItemType.WORD else []
    base = _to_list_item(
        item,
        topics=_topic_map(db, ids).get(item.id, []),
        exam_types=_exam_map(db, ids).get(item.id, []),
        source_kinds=_source_map(db, ids).get(item.id, []),
        exam_count=_exam_count_map(db, ids).get(item.id, 0),
        collocation_count=_collocation_count_map(db, vocab_ids).get(item.id, 0),
    )

    examples = [
        VocabularyExampleOut(
            english_text=e.english_text,
            chinese_text=e.chinese_text,
            target_text=e.target_text,
            target_start=e.target_start,
            target_end=e.target_end,
        )
        for e in item.examples
    ]

    collocations: list[VocabularyCollocationOut] = []
    source_name = None
    source_description = None
    if item.item_type is VocabularyItemType.WORD:
        collocations = _collocations_for_word(db, item.id)
    if item.source_links:
        primary = next(
            (link.source for link in item.source_links if link.is_primary),
            item.source_links[0].source,
        )
        if primary:
            source_name = primary.name
            source_description = primary.description

    my_state = None
    if user_key:
        state = db.scalar(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == user_key,
                UserVocabularyState.item_id == item.id,
            )
        )
        if state:
            my_state = MyVocabularyState(
                status=state.status,
                status_label=state.status.value,
                step=state.step,
                interval_days=state.interval_days,
                due_date=state.due_at.isoformat() if state.due_at else None,
                lapse_count=state.lapse_count,
                consecutive_correct=state.consecutive_correct,
            )

    detail = VocabularyDetail(**base.model_dump())
    detail.examples = examples
    detail.collocations = collocations
    detail.source_name = source_name
    detail.source_description = source_description
    detail.my_state = my_state
    return detail
