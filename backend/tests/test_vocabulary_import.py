"""首批 50 词导入测试（阶段八）。

覆盖：
1. 导入脚本对 50 条数据的写入数量与子表一致性。
2. 重复执行不重复导入（幂等）。
3. 无效数据（例句目标词找不到、重复 topic）被隔离并给出原因。
4. 待审核条目（review_status=draft / is_published=false）不进公开词池。
5. 不虚构真题次数：vocabulary_item_exam_links 恒为 0。
6. 数据文件自身字段合法性（topic / exam_type / pos / phrase_type / difficulty 都在枚举内）。
"""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.content.vocabulary_seed import VOCABULARY_ITEMS
from app.db.base import Base
from app.models.practice import AuthorizationStatus, VerificationStatus
from app.models.vocabulary import (
    ContentReviewStatus,
    TranslationPhrase,
    TranslationVocabulary,
    VocabularyItem,
    VocabularyItemExamLink,
    VocabularyItemExample,
    VocabularySource,
    VocabularySourceKind,
)
from scripts.import_vocabulary import import_items


@pytest.fixture()
def session():
    """独立的内存库，避免污染 conftest 的共享 seeded_engine。"""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False, class_=Session)
    db = factory()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


# ============================================================
# 数据文件字段合法性
# ============================================================

def test_seed_data_has_50_items() -> None:
    assert len(VOCABULARY_ITEMS) == 50


def test_seed_data_covers_three_types() -> None:
    types = {i["type"] for i in VOCABULARY_ITEMS}
    assert "word" in types
    assert "phrase" in types
    assert "collocation" in types


def test_seed_data_fields_all_valid() -> None:
    from app.models.practice import ExamType
    from app.models.vocabulary import (
        PartOfSpeech,
        PhraseType,
        VocabularyDifficulty,
        VocabularyTopic,
    )

    valid_topic = {t.value for t in VocabularyTopic}
    valid_exam = {e.value for e in ExamType}
    valid_pos = {p.value for p in PartOfSpeech}
    valid_pt = {p.value for p in PhraseType}
    valid_diff = {d.value for d in VocabularyDifficulty}

    for i, item in enumerate(VOCABULARY_ITEMS, 1):
        assert item["type"] in ("word", "phrase", "collocation"), f"{i}: type"
        assert item["headword"].strip(), f"{i}: headword"
        assert item["difficulty"] in valid_diff, f"{i}: difficulty"
        assert item["senses"], f"{i}: senses 非空"
        for topic in item["topics"]:
            assert topic in valid_topic, f"{i}: topic {topic}"
        for exam in item["exam_types"]:
            assert exam in valid_exam, f"{i}: exam {exam}"
        for sense in item["senses"]:
            assert sense["meaning"].strip(), f"{i}: meaning 非空"
            if sense["pos"] is not None:
                assert sense["pos"] in valid_pos, f"{i}: pos {sense['pos']}"
        if item["type"] in ("phrase", "collocation"):
            assert item["phrase_type"] in valid_pt, f"{i}: phrase_type"


def test_seed_data_no_duplicate_topics() -> None:
    for item in VOCABULARY_ITEMS:
        topics = item["topics"]
        assert len(topics) == len(set(topics)), f"{item['headword']} 有重复 topic"


# ============================================================
# 导入脚本：写入数量与子表一致性
# ============================================================

def test_import_writes_50_items(session: Session) -> None:
    result = import_items(session)
    assert result.failed == 0
    # seed 50 + extension 88 = 138 条
    assert result.created == 138

    session.commit()
    item_count = session.scalar(select(func.count(VocabularyItem.id)))
    vocab_count = session.scalar(select(func.count(TranslationVocabulary.id)))
    phrase_count = session.scalar(select(func.count(TranslationPhrase.id)))
    example_count = session.scalar(select(func.count(VocabularyItemExample.id)))

    assert item_count == 138
    # 40 词（seed）+ 88 词（extension）= 128 词；10 词组（collocation 在模型里也是 phrase）
    assert vocab_count == 128
    assert phrase_count == 10
    # 每词至少一条例句
    assert example_count >= 138


def test_import_idempotent(session: Session) -> None:
    first = import_items(session)
    assert first.created == 138
    session.commit()

    second = import_items(session)
    assert second.created == 0
    assert second.skipped == 138
    session.commit()

    item_count = session.scalar(select(func.count(VocabularyItem.id)))
    assert item_count == 138


def test_import_sets_draft_and_unpublished(session: Session) -> None:
    import_items(session)
    session.commit()

    counts = session.execute(
        select(VocabularyItem.review_status, VocabularyItem.is_published)
    ).all()
    for review_status, is_published in counts:
        assert review_status is ContentReviewStatus.DRAFT
        assert is_published is False


def test_import_creates_original_source(session: Session) -> None:
    import_items(session)
    session.commit()

    sources = session.scalars(select(VocabularySource)).all()
    assert len(sources) == 1
    src = sources[0]
    assert src.kind is VocabularySourceKind.ORIGINAL
    assert src.verification_status is VerificationStatus.VERIFIED
    assert src.authorization_status is AuthorizationStatus.AUTHORIZED


def test_import_no_exam_links(session: Session) -> None:
    """不虚构真题次数：导入后 exam_links 必须为 0。"""
    import_items(session)
    session.commit()

    count = session.scalar(select(func.count(VocabularyItemExamLink.id)))
    assert count == 0


# ============================================================
# 无效数据隔离
# ============================================================

def test_invalid_example_target_is_reported(session: Session) -> None:
    """例句目标词找不到时应被隔离并报错，而不是静默导入。"""
    from scripts.import_vocabulary import _example_target_offsets

    # 目标词在例句中不存在
    assert _example_target_offsets("I love China.", "heritage") is None
    # 屈折形态通过 target 指定后能找到
    assert _example_target_offsets("He dates back to 2000.", "date back to", "dates back to") == (3, 16)


def test_duplicate_topic_rejected_at_db(session: Session) -> None:
    """重复主题会触发复合主键唯一约束（在导入脚本层已被数据校验挡住）。"""
    from app.models.vocabulary import (
        VocabularyDifficulty,
        VocabularyItemTopic,
        VocabularyItemType,
        VocabularyTopic,
    )

    item = VocabularyItem(
        item_type=VocabularyItemType.WORD,
        difficulty=VocabularyDifficulty.BASIC,
        review_status=ContentReviewStatus.DRAFT,
    )
    item.vocabulary = TranslationVocabulary(headword="dup", normalized="dup")
    session.add(item)
    session.flush()

    session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic.EDUCATION))
    session.flush()
    session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic.EDUCATION))
    with pytest.raises(Exception):
        session.flush()
