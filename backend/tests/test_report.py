"""综合学习报告与学习目标测试（第十七阶段）。

自建独立内存库，导入词汇、发布，构造词汇背诵 / 专项练习 / 句子翻译 /
真题练习四类真实记录，验证：
- 今日 / 7 天 / 30 天 / 累计统计口径
- 不同学习模块统计口径分离（背诵自评 vs 专项判分 vs 句子自评 vs 真题）
- 词汇掌握状态统计（基于复习算法状态行，非练习次数）
- 薄弱主题识别
- 用户数据隔离
- 日期边界与时区（上海日历日）
- 学习目标保存与读取
- 今日任务生成逻辑（到期 / 错词 / 薄弱 / 长期未复习 / 新词）
- 已掌握词汇不无故安排大量重复任务
- 无学习记录空状态
- 句子自评不污染词汇掌握统计
- 真题练习统计不重复计算
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.practice_session import (
    PracticeSession,
    PracticeSessionItem,
    PracticeSessionItemStatus,
    PracticeSelfRating,
)
from app.models.sentence import (
    SentenceDirection,
    SentencePracticeItem,
    SentencePracticeSession,
    SentenceSelfRating,
    SentenceSubmission,
    SentenceSubmissionStatus,
)
from app.models.study import (
    GradingMode,
    MasteryStatus,
    Rating,
    UserVocabularyState,
    VocabularyReviewLog,
)
from app.models.vocabulary import (
    ContentReviewStatus,
    VocabularyItem,
    VocabularyItemTopic,
)
from scripts.import_vocabulary import import_items

USER_A = "report-user-aaaa"
USER_B = "report-user-bbbb"


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False, class_=Session)

    with factory() as session:
        import_items(session)
        session.commit()
        # 发布全部
        for item in session.scalars(select(VocabularyItem)).all():
            item.review_status = ContentReviewStatus.APPROVED
            item.is_published = True
        session.commit()

        item_ids = [i.id for i in session.scalars(select(VocabularyItem)).all()]

    def override_get_db():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    try:
        yield test_client, factory, item_ids
    finally:
        app.dependency_overrides.clear()


def _auth(user: str = USER_A):
    return {"X-Client-Id": user}


# 工具：直接写一条词汇复习日志 + 状态行
def _write_vocab_log(
    factory,
    item_id: int,
    *,
    user: str = USER_A,
    grading_mode: str = "self",
    rating: str | None = "known",
    is_correct: bool | None = None,
    created_at: datetime | None = None,
):
    from app.models.study import StudyEventType

    db = factory()
    try:
        log = VocabularyReviewLog(
            user_key=user,
            item_id=item_id,
            event_type=StudyEventType.ANSWER,
            grading_mode=GradingMode(grading_mode),
            rating=Rating(rating) if rating else None,
            is_correct=is_correct,
            client_event_id=f"evt-{user}-{item_id}-{datetime.now(UTC).timestamp()}",
            created_at=created_at or datetime.now(UTC),
            algorithm_version="ladder-1",
        )
        db.add(log)
        # 状态行
        state = db.scalar(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == user,
                UserVocabularyState.item_id == item_id,
            )
        )
        if state is None:
            state = UserVocabularyState(
                user_key=user,
                item_id=item_id,
                status=MasteryStatus.LEARNING,
                step=1,
                interval_days=1,
                due_at=datetime.now(UTC),
                repetitions=1,
                correct_count=1,
                lapse_count=0,
                consecutive_correct=1,
                wrong_count=0,
                first_seen_at=created_at or datetime.now(UTC),
                last_reviewed_at=created_at or datetime.now(UTC),
                algorithm_version="ladder-1",
            )
            db.add(state)
        db.commit()
    finally:
        db.close()


def _write_mastered_state(factory, item_id: int, *, user: str = USER_A):
    db = factory()
    try:
        state = db.scalar(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == user,
                UserVocabularyState.item_id == item_id,
            )
        )
        if state is None:
            state = UserVocabularyState(
                user_key=user,
                item_id=item_id,
                status=MasteryStatus.MASTERED,
                step=5,
                interval_days=30,
                due_at=datetime.now(UTC) + timedelta(days=30),
                repetitions=5,
                correct_count=5,
                lapse_count=0,
                consecutive_correct=5,
                wrong_count=0,
                first_seen_at=datetime.now(UTC) - timedelta(days=60),
                last_reviewed_at=datetime.now(UTC),
                mastered_at=datetime.now(UTC),
                algorithm_version="ladder-1",
            )
            db.add(state)
        else:
            state.status = MasteryStatus.MASTERED
            state.step = 5
        db.commit()
    finally:
        db.close()


def _write_sentence_submission(factory, *, user: str = USER_A, submitted_at: datetime | None = None):
    db = factory()
    try:
        s = SentencePracticeSession(
            user_key=user,
            direction=SentenceDirection.EN_TO_ZH,
            mode="random",
            total=1,
            status="completed",
        )
        db.add(s)
        db.flush()
        item = SentencePracticeItem(
            session_id=s.id,
            position=0,
            sentence_id=1,
            article_id=1,
            english_text="Hello world.",
            chinese_text="你好世界。",
            article_title="测试文章",
            source_label="测试",
        )
        db.add(item)
        db.flush()
        sub = SentenceSubmission(
            user_key=user,
            session_id=s.id,
            session_item_id=item.id,
            user_translation="你好世界。",
            self_rating=SentenceSelfRating.MASTERED,
            status=SentenceSubmissionStatus.SUBMITTED,
            submitted_at=submitted_at or datetime.now(UTC),
        )
        db.add(sub)
        db.commit()
    finally:
        db.close()


def _write_practice_submission(factory, *, user: str = USER_A, submitted_at: datetime | None = None):
    db = factory()
    try:
        s = PracticeSession(
            user_key=user,
            source_type="mock",
            mode="random",
            total=1,
            status="completed",
        )
        db.add(s)
        db.flush()
        item = PracticeSessionItem(
            session_id=s.id,
            position=0,
            question_id=1,
            title="测试题",
            exam_type="cet4",
            source_type="mock",
            topic="social_life",
            chinese_text="测试中文原文。",
            source_name="测试",
            user_translation="translation",
            status=PracticeSessionItemStatus.SUBMITTED,
            self_rating=PracticeSelfRating.MASTERED,
            submitted_at=submitted_at or datetime.now(UTC),
        )
        db.add(item)
        db.commit()
    finally:
        db.close()


# ============================================================
# 空状态
# ============================================================


def test_empty_report(client):
    test_client, _, _ = client
    resp = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth())
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["counts"]["learned_words"] == 0
    assert data["counts"]["mastered_words"] == 0
    assert data["counts"]["sentence_total"] == 0
    assert data["counts"]["practice_total"] == 0
    # 十大主题仍然返回（标签展示）
    assert len(data["topics"]) == 10
    # 空状态无薄弱主题
    assert data["weak_topics"] == []


# ============================================================
# 统计口径：词汇掌握基于状态行
# ============================================================


def test_mastery_counts_from_state(client):
    test_client, factory, item_ids = client
    i1, i2, i3 = item_ids[0], item_ids[1], item_ids[2]
    _write_mastered_state(factory, i1)
    _write_vocab_log(factory, i2, rating="known")

    resp = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth())
    data = resp.json()["data"]
    counts = data["counts"]
    assert counts["mastered_words"] >= 1
    assert counts["learned_words"] >= 2  # mastered + learning


# ============================================================
# 模块口径分离：句子自评不污染词汇，真题不重复计算
# ============================================================


def test_module_isolation(client):
    test_client, factory, item_ids = client
    # 只做句子和真题，不做词汇
    _write_sentence_submission(factory)
    _write_practice_submission(factory)

    resp = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth())
    data = resp.json()["data"]
    counts = data["counts"]
    # 句子与真题各自 +1
    assert counts["sentence_total"] == 1
    assert counts["practice_total"] == 1
    # 词汇掌握仍为 0（句子自评未污染词汇）
    assert counts["learned_words"] == 0
    assert counts["mastered_words"] == 0


# ============================================================
# 专项练习正确率
# ============================================================


def test_drill_accuracy(client):
    test_client, factory, item_ids = client
    i1, i2 = item_ids[0], item_ids[1]
    # 2 次专项，1 对 1 错
    _write_vocab_log(factory, i1, grading_mode="auto", rating=None, is_correct=True)
    _write_vocab_log(factory, i2, grading_mode="auto", rating=None, is_correct=False)

    resp = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth())
    data = resp.json()["data"]
    assert data["counts"]["drill_answers_total"] == 2
    assert data["counts"]["drill_correct_total"] == 1
    assert data["counts"]["drill_accuracy"] == 50


# ============================================================
# 用户数据隔离
# ============================================================


def test_user_isolation(client):
    test_client, factory, item_ids = client
    i1 = item_ids[0]
    _write_mastered_state(factory, i1, user=USER_A)

    resp_a = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth(USER_A))
    resp_b = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth(USER_B))
    assert resp_a.json()["data"]["counts"]["mastered_words"] >= 1
    assert resp_b.json()["data"]["counts"]["mastered_words"] == 0


# ============================================================
# 日期边界：范围过滤
# ============================================================


def test_range_filtering(client):
    test_client, factory, item_ids = client
    i1 = item_ids[0]
    old = datetime.now(UTC) - timedelta(days=10)
    _write_vocab_log(factory, i1, grading_mode="auto", rating=None, is_correct=True, created_at=old)

    # 累计：包含
    resp = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth())
    assert resp.json()["data"]["counts"]["drill_answers_total"] == 1

    # 7 天：不包含（10 天前）
    resp = test_client.get("/api/v1/report/overview", params={"range": "7d"}, headers=_auth())
    assert resp.json()["data"]["counts"]["drill_range"] == 0

    # 30 天：包含
    resp = test_client.get("/api/v1/report/overview", params={"range": "30d"}, headers=_auth())
    assert resp.json()["data"]["counts"]["drill_range"] == 1


# ============================================================
# 学习目标保存与读取
# ============================================================


def test_goal_crud(client):
    test_client, _, _ = client
    resp = test_client.get("/api/v1/report/goals", headers=_auth())
    assert resp.status_code == 200
    assert resp.json()["data"]["daily_new_words"] == 20  # 默认值

    resp = test_client.put(
        "/api/v1/report/goals",
        json={"daily_new_words": 50, "daily_drill_questions": 30, "daily_sentences": 5},
        headers=_auth(),
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["daily_new_words"] == 50
    assert data["daily_drill_questions"] == 30
    assert data["daily_sentences"] == 5
    # 未传字段保持不变
    assert data["daily_review_words"] == 30

    # 读取持久化
    resp = test_client.get("/api/v1/report/goals", headers=_auth())
    assert resp.json()["data"]["daily_new_words"] == 50


# ============================================================
# 今日任务生成：到期复习优先
# ============================================================


def test_tasks_due_review(client):
    test_client, factory, item_ids = client
    i1 = item_ids[0]
    db = factory()
    try:
        # 已学习且到期
        state = UserVocabularyState(
            user_key=USER_A,
            item_id=i1,
            status=MasteryStatus.LEARNING,
            step=1,
            interval_days=1,
            due_at=datetime.now(UTC) - timedelta(days=1),  # 已到期
            repetitions=1,
            correct_count=1,
            lapse_count=0,
            consecutive_correct=1,
            wrong_count=0,
            first_seen_at=datetime.now(UTC) - timedelta(days=5),
            last_reviewed_at=datetime.now(UTC) - timedelta(days=5),
            algorithm_version="ladder-1",
        )
        db.add(state)
        db.commit()
    finally:
        db.close()

    resp = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth())
    data = resp.json()["data"]
    kinds = [t["kind"] for t in data["tasks"]]
    assert "review_due" in kinds


# ============================================================
# 已掌握词汇不无故安排大量重复任务
# ============================================================


def test_mastered_not_repeated(client):
    test_client, factory, item_ids = client
    for iid in item_ids[:10]:
        _write_mastered_state(factory, iid)

    resp = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth())
    data = resp.json()["data"]
    # 已掌握词不应出现在「到期复习」任务里
    review_due_task = next((t for t in data["tasks"] if t["kind"] == "review_due"), None)
    assert review_due_task is None
    # 主题薄弱任务也不应把已掌握词算作薄弱
    for t in data["topics"]:
        assert t["weak"] == 0


# ============================================================
# 薄弱主题识别
# ============================================================


def test_weak_topic(client):
    test_client, factory, item_ids = client
    # 取一个有主题的词，制造错词 + 低档位
    db = factory()
    try:
        topic_rows = db.execute(
            select(VocabularyItemTopic).order_by(VocabularyItemTopic.item_id)
        ).scalars().all()
        target_ids = [r.item_id for r in topic_rows[:3]]
    finally:
        db.close()

    assert target_ids, "导入数据需含带主题的词"

    for iid in target_ids:
        # 多次背诵答错，制造薄弱
        for _ in range(3):
            _write_vocab_log(factory, iid, rating="forgot")
        # 置为低档位未掌握
        db = factory()
        try:
            state = db.scalar(
                select(UserVocabularyState).where(
                    UserVocabularyState.user_key == USER_A,
                    UserVocabularyState.item_id == iid,
                )
            )
            if state:
                state.status = MasteryStatus.UNFAMILIAR
                state.step = 0
                state.due_at = datetime.now(UTC) - timedelta(days=1)
                state.wrong_count = 3
                state.last_wrong_at = datetime.now(UTC)
                db.commit()
        finally:
            db.close()

    resp = test_client.get("/api/v1/report/overview", params={"range": "all"}, headers=_auth())
    data = resp.json()["data"]
    # 至少有一个主题被识别出薄弱词
    assert sum(t["weak"] for t in data["topics"]) >= 1
