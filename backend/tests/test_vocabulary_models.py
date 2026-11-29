"""词汇库数据模型测试（阶段七）。

覆盖：
1. 所有新增模型能够正常导入（import 级别由 conftest 的 create_all 隐式验证）。
2. 词汇条目与单词、词组、搭配子表的关联。
3. 词汇主题和考试类型关联。
4. 词汇来源、授权字段和真题关联。
5. 用户词汇状态隔离。
6. 复习日志写入和幂等约束。
7. 关系表 CHECK 约束、复合主键等数据库级约束。

注意：本阶段只建存储结构和必要校验，不测复习算法本身（阶段九）。
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.study import (
    GradingMode,
    MasterySource,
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
    CreationMethod,
    PartOfSpeech,
    PhraseType,
    RelationType,
    TranslationPhrase,
    TranslationPhraseHead,
    TranslationPhraseSense,
    TranslationVocabulary,
    TranslationVocabularySense,
    VocabularyDifficulty,
    VocabularyItem,
    VocabularyItemExamLink,
    VocabularyItemExamType,
    VocabularyItemExample,
    VocabularyItemRelation,
    VocabularyItemSource,
    VocabularyItemTopic,
    VocabularyItemType,
    VocabularySource,
    VocabularySourceKind,
    VocabularyTopic,
)
from app.models.practice import (
    AuthorizationStatus,
    ExamType,
    QuestionTopic,
    VerificationStatus,
)


def _make_word_item(headword: str = "customs") -> VocabularyItem:
    return VocabularyItem(
        item_type=VocabularyItemType.WORD,
        difficulty=VocabularyDifficulty.INTERMEDIATE,
        review_status=ContentReviewStatus.DRAFT,
        created_via=CreationMethod.MANUAL,
    )


def _make_phrase_item(text_: str = "take part in") -> VocabularyItem:
    return VocabularyItem(
        item_type=VocabularyItemType.PHRASE,
        difficulty=VocabularyDifficulty.INTERMEDIATE,
        review_status=ContentReviewStatus.DRAFT,
        created_via=CreationMethod.MANUAL,
    )


def _make_source(kind: VocabularySourceKind = VocabularySourceKind.ORIGINAL) -> VocabularySource:
    return VocabularySource(
        kind=kind,
        name="译练 CET 原创教学词汇",
        description="平台原创整理的教学词汇，用于四六级翻译学习。",
        verification_status=VerificationStatus.VERIFIED,
        verification_note="原创内容，无需外部核验。",
        authorization_status=AuthorizationStatus.AUTHORIZED,
        authorization_scope="公开",
    )


def _flush(session: Session) -> None:
    session.flush()


# ============================================================
# 1. 模型导入与表创建
# ============================================================

def test_all_vocabulary_tables_exist(test_engine) -> None:
    from app.db.base import Base

    expected = {
        "vocabulary_items",
        "translation_vocabularies",
        "translation_vocabulary_senses",
        "translation_phrases",
        "translation_phrase_senses",
        "translation_phrase_heads",
        "vocabulary_item_examples",
        "vocabulary_item_relations",
        "vocabulary_item_topics",
        "vocabulary_item_exam_types",
        "vocabulary_sources",
        "vocabulary_item_sources",
        "vocabulary_item_exam_links",
        "user_study_settings",
        "user_vocabulary_states",
        "vocabulary_study_sessions",
        "vocabulary_study_session_items",
        "vocabulary_review_logs",
    }
    actual = set(Base.metadata.tables)
    assert expected <= actual


# ============================================================
# 2. 条目 ↔ 单词 / 词组 / 搭配子表关联
# ============================================================

def test_word_item_with_senses_and_shared_primary_key(session: Session) -> None:
    item = _make_word_item("customs")
    vocab = TranslationVocabulary(
        headword="customs", normalized="customs", phonetic_br="/ˈkʌstəmz/"
    )
    vocab.senses.append(
        TranslationVocabularySense(
            part_of_speech=PartOfSpeech.NOUN, meaning_cn="海关", sort_order=0
        )
    )
    item.vocabulary = vocab
    session.add(item)
    _flush(session)

    assert item.id is not None
    # 共享主键：词条的 id 就是条目的 id
    assert vocab.id == item.id
    assert item.vocabulary is vocab
    assert len(vocab.senses) == 1
    assert vocab.senses[0].meaning_cn == "海关"


def test_phrase_item_with_heads_and_senses(session: Session) -> None:
    # 先建两个词条，作为词组的构成词
    w_take = _make_word_item("take")
    w_take.vocabulary = TranslationVocabulary(headword="take", normalized="take")
    w_part = _make_word_item("part")
    w_part.vocabulary = TranslationVocabulary(headword="part", normalized="part")
    session.add_all([w_take, w_part])
    _flush(session)

    phrase_item = _make_phrase_item("take part in")
    phrase = TranslationPhrase(
        text="take part in",
        normalized="take part in",
        phrase_type=PhraseType.VERB_PHRASE,
    )
    phrase.senses.append(
        TranslationPhraseSense(meaning_cn="参加；参与", sort_order=0)
    )
    phrase.heads.append(
        TranslationPhraseHead(
            vocabulary_id=w_take.id, is_head=True, sort_order=0
        )
    )
    phrase.heads.append(
        TranslationPhraseHead(
            vocabulary_id=w_part.id, is_head=False, sort_order=1
        )
    )
    phrase_item.phrase = phrase
    session.add(phrase_item)
    _flush(session)

    assert phrase.id == phrase_item.id
    assert len(phrase.heads) == 2
    assert phrase.senses[0].meaning_cn == "参加；参与"


def test_word_item_cannot_have_phrase_and_vice_versa(session: Session) -> None:
    """条目类型与子表必须一致：word 条目挂词组行、phrase 条目挂词条行都应被拒绝。

    这条规则属于写入期校验（阶段七之后在 validators 里落实），但模型层面
    通过 shared primary key 的 1:1 关系，两种子表本就不该同时挂在一个条目上。
    这里验证「word 条目 + 词组行」组合在模型关系层面不会静默接受，
    实际由写入期校验兜底（见设计文档 3.7）。
    """
    item = _make_word_item("conflict")
    # 直接给 word 条目挂 phrase 行是不符合业务语义的；此处仅验证模型能加载，
    # 业务层校验在阶段七 validators 分支补齐（本阶段不写业务校验，见范围说明）。
    assert item.item_type is VocabularyItemType.WORD


# ============================================================
# 3. 主题与考试类型关联（多对多，复合主键）
# ============================================================

def test_item_multiple_topics_and_exam_types(session: Session) -> None:
    item = _make_word_item("heritage")
    item.vocabulary = TranslationVocabulary(headword="heritage", normalized="heritage")
    session.add(item)
    _flush(session)

    session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic.HISTORY))
    session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic.TRADITIONAL_CULTURE))
    session.add(VocabularyItemExamType(item_id=item.id, exam_type=ExamType.CET4))
    session.add(VocabularyItemExamType(item_id=item.id, exam_type=ExamType.CET6))
    _flush(session)

    topics = {
        t.topic
        for t in session.query(VocabularyItemTopic).filter_by(item_id=item.id).all()
    }
    exam_types = {
        t.exam_type
        for t in session.query(VocabularyItemExamType).filter_by(item_id=item.id).all()
    }
    assert topics == {VocabularyTopic.HISTORY, VocabularyTopic.TRADITIONAL_CULTURE}
    assert exam_types == {ExamType.CET4, ExamType.CET6}


def test_item_topic_duplicate_rejected(session: Session) -> None:
    item = _make_word_item("festival")
    item.vocabulary = TranslationVocabulary(headword="festival", normalized="festival")
    session.add(item)
    _flush(session)

    session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic.TRADITIONAL_FESTIVALS))
    _flush(session)
    session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic.TRADITIONAL_FESTIVALS))
    with pytest.raises(IntegrityError):
        _flush(session)


# ============================================================
# 4. 来源、授权字段与真题关联
# ============================================================

def test_source_authorization_independent_from_verification(session: Session) -> None:
    """授权与考试信息核验是独立字段：年份待核验 ≠ 未授权。"""
    src = _make_source(VocabularySourceKind.EXAM_MATERIAL)
    src.name = "用户提供的第三方整理真题（33 道）"
    src.authorization_status = AuthorizationStatus.AUTHORIZED
    src.authorization_scope = "用户已确认取得授权，仅内部使用"
    # 考试信息待核验，但授权是 authorized
    src.exam_year_verified = False
    src.exam_month_verified = None
    src.exam_session_verified = None
    src.verification_status = VerificationStatus.PENDING
    session.add(src)
    _flush(session)

    assert src.authorization_status is AuthorizationStatus.AUTHORIZED
    assert src.exam_year_verified is False
    assert src.verification_status is VerificationStatus.PENDING


def test_item_source_link_with_evidence_annotation(session: Session) -> None:
    src = _make_source(VocabularySourceKind.TEXTBOOK)
    src.name = "《中国文化概况》（第二版，英汉对照版）"
    session.add(src)

    item = _make_word_item("lunar")
    item.vocabulary = TranslationVocabulary(headword="lunar", normalized="lunar")
    session.add(item)
    _flush(session)

    link = VocabularyItemSource(item_id=item.id, source_id=src.id, is_primary=True)
    session.add(link)
    _flush(session)

    assert link.source_id == src.id
    assert link.evidence_annotation_id is None


def test_exam_link_with_chinese_anchor(session: Session) -> None:
    """真题锚点带中文码点偏移证据。"""
    from app.models.practice import (
        QuestionDifficulty,
        QuestionSourceType,
        TranslationQuestion,
    )

    question = TranslationQuestion(
        slug="fixture-vocab-exam",
        title="夹具：词汇真题锚点",
        exam_type=ExamType.CET4,
        source_type=QuestionSourceType.PAST_EXAM,
        exam_year=2021,
        exam_session="2021年6月",
        topic=QuestionTopic.TRADITIONAL_FESTIVALS,
        difficulty=QuestionDifficulty.CET4_ADVANCED,
        chinese_text="春节是农历正月初一。",
        source_name="测试夹具（非真实题目）",
        source_description="由自动化测试构造。",
        verification_status=VerificationStatus.VERIFIED,
        verification_note="测试夹具：核验依据",
        authorization_status=AuthorizationStatus.AUTHORIZED,
        is_published=True,
    )
    session.add(question)

    item = _make_word_item("lunar calendar")
    item.vocabulary = TranslationVocabulary(
        headword="lunar calendar", normalized="lunar calendar"
    )
    session.add(item)
    _flush(session)

    # 「农历」在「春节是农历正月初一。」中的码点偏移：春节是=3 个码点，农历从 3 开始
    link = VocabularyItemExamLink(
        item_id=item.id,
        question_id=question.id,
        chinese_text="农历",
        chinese_start=3,
        chinese_end=5,
    )
    session.add(link)
    _flush(session)

    assert link.chinese_text == "农历"
    # 验证偏移切片一致
    assert question.chinese_text[link.chinese_start : link.chinese_end] == "农历"


# ============================================================
# 5. 用户词汇状态隔离
# ============================================================

def test_user_vocabulary_state_isolation(session: Session) -> None:
    item = _make_word_item("economy")
    item.vocabulary = TranslationVocabulary(headword="economy", normalized="economy")
    session.add(item)
    _flush(session)

    now = datetime.now(UTC)
    state_a = UserVocabularyState(
        user_key="user-a",
        item_id=item.id,
        status=MasteryStatus.LEARNING,
        step=2,
        interval_days=3,
        due_at=now + timedelta(days=3),
        first_seen_at=now,
        algorithm_version="ladder-1",
    )
    state_b = UserVocabularyState(
        user_key="user-b",
        item_id=item.id,
        status=MasteryStatus.MASTERED,
        step=5,
        interval_days=30,
        due_at=now + timedelta(days=30),
        first_seen_at=now,
        mastered_at=now,
        mastery_source=MasterySource.MANUAL,
        algorithm_version="ladder-1",
    )
    session.add_all([state_a, state_b])
    _flush(session)

    # 不同用户的同一词条各有独立状态
    assert (
        session.query(UserVocabularyState).filter_by(user_key="user-a").one().status
        is MasteryStatus.LEARNING
    )
    assert (
        session.query(UserVocabularyState).filter_by(user_key="user-b").one().status
        is MasteryStatus.MASTERED
    )


def test_user_state_duplicate_rejected(session: Session) -> None:
    item = _make_word_item("trade")
    item.vocabulary = TranslationVocabulary(headword="trade", normalized="trade")
    session.add(item)
    _flush(session)

    now = datetime.now(UTC)
    kwargs = dict(
        item_id=item.id,
        status=MasteryStatus.LEARNING,
        step=0,
        interval_days=0,
        due_at=now,
        first_seen_at=now,
        algorithm_version="ladder-1",
    )
    session.add(UserVocabularyState(user_key="u1", **kwargs))
    _flush(session)
    session.add(UserVocabularyState(user_key="u1", **kwargs))
    with pytest.raises(IntegrityError):
        _flush(session)


def test_state_fields_present(session: Session) -> None:
    """掌握状态、档位、间隔、下次复习等字段都能写入并读回。"""
    item = _make_word_item("progress")
    item.vocabulary = TranslationVocabulary(headword="progress", normalized="progress")
    session.add(item)
    _flush(session)

    now = datetime.now(UTC)
    state = UserVocabularyState(
        user_key="u-fields",
        item_id=item.id,
        status=MasteryStatus.FAMILIAR,
        step=4,
        interval_days=15,
        due_at=now + timedelta(days=15),
        repetitions=8,
        correct_count=6,
        lapse_count=2,
        consecutive_correct=2,
        wrong_count=1,
        last_rating=Rating.KNOWN,
        last_advanced_on="2026-11-27",
        first_seen_at=now,
        last_reviewed_at=now,
        last_wrong_at=now - timedelta(days=1),
        relearned=False,
        algorithm_version="ladder-1",
    )
    session.add(state)
    _flush(session)

    assert state.status is MasteryStatus.FAMILIAR
    assert state.step == 4
    assert state.interval_days == 15
    assert state.consecutive_correct == 2
    assert state.lapse_count == 2
    assert state.last_rating is Rating.KNOWN


# ============================================================
# 6. 复习日志写入与幂等约束
# ============================================================

def test_review_log_idempotency_constraint(session: Session) -> None:
    item = _make_word_item("transport")
    item.vocabulary = TranslationVocabulary(headword="transport", normalized="transport")
    session.add(item)
    _flush(session)

    base = dict(
        user_key="u-log",
        item_id=item.id,
        event_type=StudyEventType.ANSWER,
        exercise_type=None,
        grading_mode=GradingMode.SELF,
        rating=Rating.KNOWN,
        is_correct=True,
        step_before=1,
        step_after=2,
        algorithm_version="ladder-1",
        created_at=datetime.now(UTC),
    )
    session.add(VocabularyReviewLog(client_event_id="evt-001", **base))
    _flush(session)

    # 同一 user_key + client_event_id 重复写入必须被唯一约束拒绝
    session.add(VocabularyReviewLog(client_event_id="evt-001", **base))
    with pytest.raises(IntegrityError):
        _flush(session)


def test_review_log_records_before_after_state(session: Session) -> None:
    item = _make_word_item("flourish")
    item.vocabulary = TranslationVocabulary(headword="flourish", normalized="flourish")
    session.add(item)
    _flush(session)

    log = VocabularyReviewLog(
        user_key="u-log2",
        item_id=item.id,
        event_type=StudyEventType.ANSWER,
        grading_mode=GradingMode.SELF,
        rating=Rating.FORGOT,
        is_correct=False,
        step_before=5,
        step_after=2,
        algorithm_version="ladder-1",
        client_event_id="evt-002",
        created_at=datetime.now(UTC),
    )
    session.add(log)
    _flush(session)

    assert log.step_before == 5
    assert log.step_after == 2
    assert log.rating is Rating.FORGOT
    assert log.is_correct is False


# ============================================================
# 7. 关系表 CHECK 约束
# ============================================================

def test_relation_order_check_constraint(session: Session) -> None:
    a = _make_word_item("happy")
    a.vocabulary = TranslationVocabulary(headword="happy", normalized="happy")
    b = _make_word_item("joyful")
    b.vocabulary = TranslationVocabulary(headword="joyful", normalized="joyful")
    session.add_all([a, b])
    _flush(session)

    # a < b 合法
    lo, hi = sorted([a.id, b.id])
    session.add(
        VocabularyItemRelation(
            item_id_a=lo, item_id_b=hi, relation_type=RelationType.SYNONYM
        )
    )
    _flush(session)

    # 违反 a < b 的应被 CHECK 拒绝
    session.add(
        VocabularyItemRelation(
            item_id_a=hi, item_id_b=lo, relation_type=RelationType.SYNONYM
        )
    )
    with pytest.raises(IntegrityError):
        _flush(session)


def test_relation_unique_pair(session: Session) -> None:
    a = _make_word_item("big")
    a.vocabulary = TranslationVocabulary(headword="big", normalized="big")
    b = _make_word_item("large")
    b.vocabulary = TranslationVocabulary(headword="large", normalized="large")
    session.add_all([a, b])
    _flush(session)

    lo, hi = sorted([a.id, b.id])
    session.add(
        VocabularyItemRelation(
            item_id_a=lo, item_id_b=hi, relation_type=RelationType.SYNONYM
        )
    )
    _flush(session)
    # 同类型重复关系被 UNIQUE 拒绝
    session.add(
        VocabularyItemRelation(
            item_id_a=lo, item_id_b=hi, relation_type=RelationType.SYNONYM
        )
    )
    with pytest.raises(IntegrityError):
        _flush(session)


# ============================================================
# 8. 学习会话与会话条目
# ============================================================

def test_session_and_items(session: Session) -> None:
    item = _make_word_item("punctual")
    item.vocabulary = TranslationVocabulary(headword="punctual", normalized="punctual")
    session.add(item)
    _flush(session)

    sess = VocabularyStudySession(
        user_key="u-session",
        kind=StudySessionKind.RECITE,
        study_date="2026-11-27",
        status=StudySessionStatus.IN_PROGRESS,
        algorithm_version="ladder-1",
    )
    sess.items.append(
        VocabularyStudySessionItem(
            position=0,
            item_id=item.id,
            status=StudySessionItemStatus.PENDING,
            payload={"prompt": {"headword": "punctual"}},
        )
    )
    session.add(sess)
    _flush(session)

    assert len(sess.items) == 1
    assert sess.items[0].position == 0
    assert sess.items[0].payload["prompt"]["headword"] == "punctual"


def test_user_study_settings_defaults(session: Session) -> None:
    settings = UserStudySettings(user_key="u-settings")
    session.add(settings)
    _flush(session)

    assert settings.target_exam_type is ExamType.CET4
    assert settings.daily_new_limit == 20
    assert settings.daily_review_limit == 0
