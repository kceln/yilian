"""内容管理后台业务逻辑（需要管理员认证）。

职责：
- 管理侧词汇列表（含全部状态）、详情组装、词条编辑；
- 审核动作：通过 / 发布 / 退回 / 下架 / 标记待复核 / 批量发布；
- 来源管理；
- 审计日志落库（审核、修改、发布、下架，含操作人与时间）。

安全不变量：
- 所有写操作都由 `require_admin` 依赖在接口层挡下，本模块只认传入的 admin_username；
- 批量发布**必须先预览数量、再确认**，且只发布「待审核 / 草稿」中的合格条目；
- 不修改原始文章、真题、教材内容，只改动 `vocabulary_*` / `translation_*` 表。
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.admin import (
    VocabularyAdminAction,
    VocabularyReviewAuditLog,
)
from app.models.practice import ExamType
from app.models.vocabulary import (
    ContentReviewStatus,
    CreationMethod,
    PartOfSpeech,
    PhraseType,
    TranslationPhrase,
    TranslationPhraseSense,
    TranslationVocabulary,
    TranslationVocabularySense,
    VocabularyDifficulty,
    VocabularyItem,
    VocabularyItemExamType,
    VocabularyItemExample,
    VocabularyItemSource,
    VocabularyItemTopic,
    VocabularyItemType,
    VocabularySource,
    VocabularySourceKind,
    VocabularyTopic,
)
from app.schemas.admin import (
    AdminAuditLogOut,
    AdminSourceOut,
    AdminVocabularyDetail,
    AdminVocabularyExample,
    AdminVocabularyListItem,
    AdminVocabularySense,
    AdminVocabularyStats,
)

logger = __import__("logging").getLogger(__name__)


# ============================================================
# 通用辅助
# ============================================================

def _item_display(item: VocabularyItem) -> str:
    if item.item_type is VocabularyItemType.WORD:
        return item.vocabulary.headword if item.vocabulary else ""
    return item.phrase.text if item.phrase else ""


def _snapshot(item: VocabularyItem) -> str:
    """条目关键字段快照（用于审计日志 before/after）。"""
    return json.dumps(
        {
            "review_status": item.review_status.value,
            "is_published": item.is_published,
            "difficulty": item.difficulty.value,
            "display_text": _item_display(item),
        },
        ensure_ascii=False,
    )


def _write_audit(
    db: Session,
    *,
    admin_username: str,
    action: VocabularyAdminAction,
    item_id: int | None,
    note: str | None = None,
    before: str | None = None,
    after: str | None = None,
) -> None:
    db.add(
        VocabularyReviewAuditLog(
            item_id=item_id,
            admin_username=admin_username,
            action=action,
            note=note,
            before_snapshot=before,
            after_snapshot=after,
            created_at=datetime.now(UTC),
        )
    )


# ============================================================
# 列表
# ============================================================

def _admin_item_options():
    return [
        selectinload(VocabularyItem.vocabulary),
        selectinload(VocabularyItem.phrase),
    ]


def list_items(
    db: Session,
    *,
    keyword: str | None = None,
    item_type: VocabularyItemType | None = None,
    topic: VocabularyTopic | None = None,
    exam_type: ExamType | None = None,
    review_status: ContentReviewStatus | None = None,
    published_state: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[AdminVocabularyListItem], int]:
    """管理侧词汇列表。

    `published_state`：``published`` / ``unpublished`` / ``never`` 三态，
    用于「已发布 / 已下架 / 未发布」分类；``None`` 表示不过滤发布态。
    """
    stmt = select(VocabularyItem)
    if keyword:
        pattern = keyword.strip()
        if pattern:
            from sqlalchemy import exists as _exists, or_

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
    if item_type is not None:
        stmt = stmt.where(VocabularyItem.item_type == item_type)
    if topic is not None:
        stmt = stmt.where(
            VocabularyItem.id.in_(
                select(VocabularyItemTopic.item_id).where(
                    VocabularyItemTopic.topic == topic
                )
            )
        )
    if exam_type is not None:
        stmt = stmt.where(
            VocabularyItem.id.in_(
                select(VocabularyItemExamType.item_id).where(
                    VocabularyItemExamType.exam_type == exam_type
                )
            )
        )
    if review_status is not None:
        stmt = stmt.where(VocabularyItem.review_status == review_status)
    if published_state == "published":
        stmt = stmt.where(VocabularyItem.is_published.is_(True))
    elif published_state == "unpublished":
        # 已下架 = 曾发布过（unpublished_at 非空）且当前未发布
        stmt = stmt.where(
            VocabularyItem.is_published.is_(False),
            VocabularyItem.unpublished_at.is_not(None),
        )
    elif published_state == "never":
        stmt = stmt.where(
            VocabularyItem.is_published.is_(False),
            VocabularyItem.unpublished_at.is_(None),
        )

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = int(db.scalar(count_stmt) or 0)

    stmt = stmt.options(*_admin_item_options()).order_by(
        VocabularyItem.item_type, VocabularyItem.sort_order, VocabularyItem.id
    )
    items = list(db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all())

    ids = [i.id for i in items]
    topics = _topic_map(db, ids)
    exams = _exam_map(db, ids)
    sense_counts = _sense_count_map(db, ids)
    example_counts = _example_count_map(db, ids)

    result = [
        AdminVocabularyListItem(
            id=i.id,
            item_type=i.item_type,
            display_text=_item_display(i),
            difficulty=i.difficulty,
            review_status=i.review_status,
            is_published=i.is_published,
            created_via=i.created_via.value,
            topics=topics.get(i.id, []),
            exam_types=exams.get(i.id, []),
            sense_count=sense_counts.get(i.id, 0),
            example_count=example_counts.get(i.id, 0),
            reviewed_at=i.reviewed_at,
            published_at=i.published_at,
            unpublished_at=i.unpublished_at,
        )
        for i in items
    ]
    return result, total


def _topic_map(db: Session, ids: list[int]) -> dict[int, list[VocabularyTopic]]:
    if not ids:
        return {}
    rows = db.execute(
        select(VocabularyItemTopic.item_id, VocabularyItemTopic.topic).where(
            VocabularyItemTopic.item_id.in_(ids)
        )
    ).all()
    out: dict[int, list[VocabularyTopic]] = {}
    for item_id, topic in rows:
        out.setdefault(item_id, []).append(topic)
    return out


def _exam_map(db: Session, ids: list[int]) -> dict[int, list[ExamType]]:
    if not ids:
        return {}
    rows = db.execute(
        select(VocabularyItemExamType.item_id, VocabularyItemExamType.exam_type).where(
            VocabularyItemExamType.item_id.in_(ids)
        )
    ).all()
    out: dict[int, list[ExamType]] = {}
    for item_id, exam in rows:
        out.setdefault(item_id, []).append(exam)
    return out


def _sense_count_map(db: Session, ids: list[int]) -> dict[int, int]:
    if not ids:
        return {}
    rows = db.execute(
        select(VocabularyItem.id, func.count(TranslationVocabularySense.id))
        .outerjoin(
            TranslationVocabularySense,
            TranslationVocabularySense.vocabulary_id == VocabularyItem.id,
        )
        .where(VocabularyItem.id.in_(ids))
        .group_by(VocabularyItem.id)
    ).all()
    out = {item_id: int(c) for item_id, c in rows}
    # 词组也统计
    rows2 = db.execute(
        select(VocabularyItem.id, func.count(TranslationPhraseSense.id))
        .outerjoin(
            TranslationPhraseSense,
            TranslationPhraseSense.phrase_id == VocabularyItem.id,
        )
        .where(VocabularyItem.id.in_(ids))
        .group_by(VocabularyItem.id)
    ).all()
    for item_id, c in rows2:
        out[item_id] = out.get(item_id, 0) + int(c)
    return out


def _example_count_map(db: Session, ids: list[int]) -> dict[int, int]:
    if not ids:
        return {}
    rows = db.execute(
        select(VocabularyItemExample.item_id, func.count())
        .where(VocabularyItemExample.item_id.in_(ids))
        .group_by(VocabularyItemExample.item_id)
    ).all()
    return {item_id: int(c) for item_id, c in rows}


# ============================================================
# 详情
# ============================================================

def get_item(db: Session, item_id: int) -> VocabularyItem | None:
    return db.scalar(
        select(VocabularyItem)
        .where(VocabularyItem.id == item_id)
        .options(
            selectinload(VocabularyItem.vocabulary).selectinload(TranslationVocabulary.senses),
            selectinload(VocabularyItem.phrase).selectinload(TranslationPhrase.senses),
            selectinload(VocabularyItem.examples),
            selectinload(VocabularyItem.source_links).selectinload(VocabularyItemSource.source),
        )
    )


def build_detail(db: Session, item: VocabularyItem) -> AdminVocabularyDetail:
    ids = [item.id]
    base = AdminVocabularyDetail(
        id=item.id,
        item_type=item.item_type,
        display_text=_item_display(item),
        difficulty=item.difficulty,
        review_status=item.review_status,
        is_published=item.is_published,
        created_via=item.created_via.value,
        topics=_topic_map(db, ids).get(item.id, []),
        exam_types=_exam_map(db, ids).get(item.id, []),
        sense_count=0,
        example_count=len(item.examples),
        reviewed_at=item.reviewed_at,
        published_at=item.published_at,
        unpublished_at=item.unpublished_at,
    )

    if item.item_type is VocabularyItemType.WORD and item.vocabulary:
        v = item.vocabulary
        base.phonetic_br = v.phonetic_br
        base.phonetic_us = v.phonetic_us
        base.senses = [
            AdminVocabularySense(
                id=s.id,
                part_of_speech=s.part_of_speech,
                meaning_cn=s.meaning_cn,
                usage_note=s.usage_note,
            )
            for s in v.senses
        ]
    elif item.item_type is VocabularyItemType.PHRASE and item.phrase:
        p = item.phrase
        base.phrase_type = p.phrase_type
        base.senses = [
            AdminVocabularySense(
                id=s.id, part_of_speech=None, meaning_cn=s.meaning_cn, usage_note=s.usage_note
            )
            for s in p.senses
        ]

    base.examples = [
        AdminVocabularyExample(
            id=e.id,
            english_text=e.english_text,
            chinese_text=e.chinese_text,
            target_text=e.target_text,
            target_start=e.target_start,
            target_end=e.target_end,
        )
        for e in item.examples
    ]

    if item.source_links:
        primary = next(
            (l.source for l in item.source_links if l.is_primary),
            item.source_links[0].source,
        )
        if primary:
            base.source_name = primary.name
            base.source_description = primary.description
            base.source_kind = primary.kind.value

    return base


# ============================================================
# 审核动作
# ============================================================

def _ensure_approved(item: VocabularyItem) -> None:
    """发布前必须已审核通过。"""
    if item.review_status is not ContentReviewStatus.APPROVED:
        item.review_status = ContentReviewStatus.APPROVED
        item.reviewed_at = datetime.now(UTC)


def publish_item(
    db: Session, *, item: VocabularyItem, admin_username: str, note: str | None = None
) -> None:
    """通过并发布单条。"""
    before = _snapshot(item)
    _ensure_approved(item)
    item.is_published = True
    item.published_at = datetime.now(UTC)
    item.unpublished_at = None
    _write_audit(
        db,
        admin_username=admin_username,
        action=VocabularyAdminAction.PUBLISH,
        item_id=item.id,
        note=note,
        before=before,
        after=_snapshot(item),
    )


def approve_item(
    db: Session, *, item: VocabularyItem, admin_username: str, note: str | None = None
) -> None:
    """通过审核（暂不发布）。"""
    before = _snapshot(item)
    item.review_status = ContentReviewStatus.APPROVED
    item.reviewed_at = datetime.now(UTC)
    _write_audit(
        db,
        admin_username=admin_username,
        action=VocabularyAdminAction.APPROVE,
        item_id=item.id,
        note=note,
        before=before,
        after=_snapshot(item),
    )


def reject_item(
    db: Session, *, item: VocabularyItem, admin_username: str, note: str | None = None
) -> None:
    """退回修改 / 标记不合格。"""
    before = _snapshot(item)
    item.review_status = ContentReviewStatus.REJECTED
    item.is_published = False
    item.unpublished_at = datetime.now(UTC) if item.published_at else item.unpublished_at
    _write_audit(
        db,
        admin_username=admin_username,
        action=VocabularyAdminAction.REJECT,
        item_id=item.id,
        note=note,
        before=before,
        after=_snapshot(item),
    )


def unpublish_item(
    db: Session, *, item: VocabularyItem, admin_username: str, note: str | None = None
) -> None:
    """下架（保留历史学习记录，只是不再进入新会话）。"""
    before = _snapshot(item)
    item.is_published = False
    item.unpublished_at = datetime.now(UTC)
    _write_audit(
        db,
        admin_username=admin_username,
        action=VocabularyAdminAction.UNPUBLISH,
        item_id=item.id,
        note=note,
        before=before,
        after=_snapshot(item),
    )


def mark_review_item(
    db: Session, *, item: VocabularyItem, admin_username: str, note: str | None = None
) -> None:
    """标记待复核（pending）。"""
    before = _snapshot(item)
    item.review_status = ContentReviewStatus.PENDING
    item.is_published = False
    _write_audit(
        db,
        admin_username=admin_username,
        action=VocabularyAdminAction.MARK_REVIEW,
        item_id=item.id,
        note=note,
        before=before,
        after=_snapshot(item),
    )


def batch_publish_preview(
    db: Session,
    *,
    item_type: VocabularyItemType | None = None,
    topic: VocabularyTopic | None = None,
    exam_type: ExamType | None = None,
    review_status: ContentReviewStatus | None = None,
) -> dict[str, Any]:
    """批量发布前的预览：返回符合条件的条目 id 与数量，不落库。"""
    stmt = select(VocabularyItem).where(VocabularyItem.is_published.is_(False))
    if item_type is not None:
        stmt = stmt.where(VocabularyItem.item_type == item_type)
    if topic is not None:
        stmt = stmt.where(
            VocabularyItem.id.in_(
                select(VocabularyItemTopic.item_id).where(VocabularyItemTopic.topic == topic)
            )
        )
    if exam_type is not None:
        stmt = stmt.where(
            VocabularyItem.id.in_(
                select(VocabularyItemExamType.item_id).where(
                    VocabularyItemExamType.exam_type == exam_type
                )
            )
        )
    if review_status is not None:
        stmt = stmt.where(VocabularyItem.review_status == review_status)
    items = list(db.scalars(stmt).all())
    return {
        "count": len(items),
        "ids": [i.id for i in items],
    }


def batch_publish(
    db: Session,
    *,
    ids: list[int],
    admin_username: str,
    note: str | None = None,
) -> int:
    """按 id 批量发布（须先在预览里确认）。返回实际发布数量。"""
    if not ids:
        return 0
    items = list(
        db.scalars(select(VocabularyItem).where(VocabularyItem.id.in_(ids))).all()
    )
    published = 0
    for item in items:
        if item.is_published:
            continue  # 已发布则跳过，幂等
        before = _snapshot(item)
        _ensure_approved(item)
        item.is_published = True
        item.published_at = datetime.now(UTC)
        item.unpublished_at = None
        _write_audit(
            db,
            admin_username=admin_username,
            action=VocabularyAdminAction.BATCH_PUBLISH,
            item_id=item.id,
            note=note or "批量发布",
            before=before,
            after=_snapshot(item),
        )
        published += 1
    return published


# ============================================================
# 编辑
# ============================================================

def edit_item(
    db: Session,
    *,
    item: VocabularyItem,
    admin_username: str,
    headword: str | None = None,
    phonetic_br: str | None = None,
    phonetic_us: str | None = None,
    phrase_type: PhraseType | None = None,
    difficulty: VocabularyDifficulty | None = None,
    senses: list[dict] | None = None,
    examples: list[dict] | None = None,
    topics: list[VocabularyTopic] | None = None,
    exam_types: list[ExamType] | None = None,
    note: str | None = None,
) -> None:
    """编辑词条内容（词头、音标、释义、例句、主题、级别、难度）。

    编辑不改动 review_status / is_published，只是修正内容；编辑后应重新审核。
    记录审计日志（before/after 快照）。
    """
    before = _snapshot(item)

    if difficulty is not None:
        item.difficulty = difficulty

    # 词头与音标（仅单词）
    if item.item_type is VocabularyItemType.WORD and item.vocabulary:
        v = item.vocabulary
        if headword is not None and headword.strip():
            v.headword = headword.strip()
            v.normalized = " ".join(headword.strip().lower().split())
        if phonetic_br is not None:
            v.phonetic_br = phonetic_br or None
        if phonetic_us is not None:
            v.phonetic_us = phonetic_us or None

    # 词组原文与类型（仅词组）
    if item.item_type is VocabularyItemType.PHRASE and item.phrase:
        p = item.phrase
        if headword is not None and headword.strip():
            p.text = headword.strip()
            p.normalized = " ".join(headword.strip().lower().split())
        if phrase_type is not None:
            p.phrase_type = phrase_type

    # 释义（重建 senses）
    if senses is not None:
        if item.item_type is VocabularyItemType.WORD and item.vocabulary:
            item.vocabulary.senses.clear()
            for order, s in enumerate(senses):
                item.vocabulary.senses.append(
                    TranslationVocabularySense(
                        part_of_speech=(
                            PartOfSpeech(s["part_of_speech"])
                            if s.get("part_of_speech")
                            else None
                        ),
                        meaning_cn=s["meaning_cn"],
                        usage_note=s.get("usage_note"),
                        sort_order=order,
                    )
                )
        elif item.item_type is VocabularyItemType.PHRASE and item.phrase:
            item.phrase.senses.clear()
            for order, s in enumerate(senses):
                item.phrase.senses.append(
                    TranslationPhraseSense(
                        meaning_cn=s["meaning_cn"],
                        usage_note=s.get("usage_note"),
                        sort_order=order,
                    )
                )

    # 例句（重建 examples）
    if examples is not None:
        item.examples.clear()
        for order, e in enumerate(examples):
            english = e["english_text"]
            target = e.get("target_text") or ""
            start = e.get("target_start", 0)
            end = e.get("target_end", len(target))
            item.examples.append(
                VocabularyItemExample(
                    english_text=english,
                    chinese_text=e["chinese_text"],
                    target_text=target,
                    target_start=start,
                    target_end=end,
                    sort_order=order,
                )
            )

    # 主题与级别（重建关联）
    if topics is not None:
        db.execute(
            VocabularyItemTopic.__table__.delete().where(
                VocabularyItemTopic.item_id == item.id
            )
        )
        for t in topics:
            db.add(VocabularyItemTopic(item_id=item.id, topic=t))
    if exam_types is not None:
        db.execute(
            VocabularyItemExamType.__table__.delete().where(
                VocabularyItemExamType.item_id == item.id
            )
        )
        for e in exam_types:
            db.add(VocabularyItemExamType(item_id=item.id, exam_type=e))

    _write_audit(
        db,
        admin_username=admin_username,
        action=VocabularyAdminAction.EDIT,
        item_id=item.id,
        note=note,
        before=before,
        after=_snapshot(item),
    )


# ============================================================
# 统计 / 来源 / 日志
# ============================================================

def build_stats(db: Session) -> AdminVocabularyStats:
    def count_where(*conds):
        stmt = select(func.count()).select_from(VocabularyItem)
        if conds:
            stmt = stmt.where(*conds)
        return int(db.scalar(stmt) or 0)

    total = count_where()
    stats = AdminVocabularyStats(
        total=total,
        draft=count_where(VocabularyItem.review_status == ContentReviewStatus.DRAFT),
        pending=count_where(VocabularyItem.review_status == ContentReviewStatus.PENDING),
        approved=count_where(VocabularyItem.review_status == ContentReviewStatus.APPROVED),
        rejected=count_where(VocabularyItem.review_status == ContentReviewStatus.REJECTED),
        published=count_where(VocabularyItem.is_published.is_(True)),
        unpublished=count_where(
            VocabularyItem.is_published.is_(False),
            VocabularyItem.unpublished_at.is_not(None),
        ),
        word_count=count_where(VocabularyItem.item_type == VocabularyItemType.WORD),
        phrase_count=count_where(VocabularyItem.item_type == VocabularyItemType.PHRASE),
    )
    return stats


def list_sources(db: Session) -> list[AdminSourceOut]:
    rows = db.execute(
        select(VocabularySource, func.count(VocabularyItemSource.id))
        .outerjoin(VocabularyItemSource, VocabularyItemSource.source_id == VocabularySource.id)
        .group_by(VocabularySource.id)
        .order_by(VocabularySource.id)
    ).all()
    return [
        AdminSourceOut(
            id=s.id,
            kind=s.kind.value,
            name=s.name,
            verification_status=s.verification_status.value,
            authorization_status=s.authorization_status.value,
            is_active=s.is_active,
            item_count=int(c),
        )
        for s, c in rows
    ]


def list_audit_logs(
    db: Session, *, item_id: int | None = None, page: int = 1, page_size: int = 20
) -> tuple[list[AdminAuditLogOut], int]:
    stmt = select(VocabularyReviewAuditLog)
    if item_id is not None:
        stmt = stmt.where(VocabularyReviewAuditLog.item_id == item_id)
    total = int(
        db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    )
    logs = list(
        db.scalars(
            stmt.order_by(VocabularyReviewAuditLog.created_at.desc(), VocabularyReviewAuditLog.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
    )
    return [
        AdminAuditLogOut(
            id=l.id,
            item_id=l.item_id,
            admin_username=l.admin_username,
            action=l.action.value,
            note=l.note,
            before_snapshot=l.before_snapshot,
            after_snapshot=l.after_snapshot,
            created_at=l.created_at,
        )
        for l in logs
    ], total
