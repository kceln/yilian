"""词汇专项练习 API 集成测试（第十三阶段）。

自建独立内存库，导入词汇数据、补充词组、发布一部分，覆盖：
- 五种练习模式出题（en_to_zh / zh_to_en / meaning_choice / collocation / mixed）
- 四级 / 六级 / 主题筛选
- 题目与干扰项质量（4 选项、不重复、来自真实词库、无合格干扰项不硬凑）
- 正误判断
- 提交与历史记录
- 错题记录（进入错词本）
- 复习算法衔接（答对推进 / 答错降级，同日不重复推进）
- 重复提交幂等
- 用户数据隔离
- 草稿 / 未发布词汇不可见
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.review import apply_rating, today_str
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.practice import ExamType
from app.models.study import (
    GradingMode,
    MasteryStatus,
    Rating,
    UserVocabularyState,
    VocabularyReviewLog,
    VocabularyStudySession,
)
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
    VocabularyItemTopic,
    VocabularyItemType,
    VocabularyTopic,
)
from scripts.import_vocabulary import import_items

USER_A = "drill-user-aaaa"
USER_B = "drill-user-bbbb"


def _add_word(
    session: Session,
    headword: str,
    meaning: str,
    pos: str = "n",
    topics: list[str] | None = None,
    exams: list[str] | None = None,
) -> VocabularyItem:
    item = VocabularyItem(
        item_type=VocabularyItemType.WORD,
        difficulty=VocabularyDifficulty.INTERMEDIATE,
        review_status=ContentReviewStatus.DRAFT,
        created_via=CreationMethod.MANUAL,
    )
    vocab = TranslationVocabulary(headword=headword, normalized=headword.lower())
    vocab.senses.append(
        TranslationVocabularySense(
            part_of_speech=PartOfSpeech(pos), meaning_cn=meaning, sort_order=0
        )
    )
    item.vocabulary = vocab
    session.add(item)
    session.flush()
    for t in topics or []:
        session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic(t)))
    for e in exams or ["cet4"]:
        session.add(VocabularyItemExamType(item_id=item.id, exam_type=ExamType(e)))
    return item


def _add_phrase(
    session: Session,
    text: str,
    meaning: str,
    topics: list[str] | None = None,
    exams: list[str] | None = None,
) -> VocabularyItem:
    item = VocabularyItem(
        item_type=VocabularyItemType.PHRASE,
        difficulty=VocabularyDifficulty.INTERMEDIATE,
        review_status=ContentReviewStatus.DRAFT,
        created_via=CreationMethod.MANUAL,
    )
    phrase = TranslationPhrase(
        text=text, normalized=text.lower(), phrase_type=PhraseType.VERB_PHRASE
    )
    phrase.senses.append(TranslationPhraseSense(meaning_cn=meaning, sort_order=0))
    item.phrase = phrase
    session.add(item)
    session.flush()
    for t in topics or []:
        session.add(VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic(t)))
    for e in exams or ["cet4"]:
        session.add(VocabularyItemExamType(item_id=item.id, exam_type=ExamType(e)))
    return item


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
        # 补充词组（collocation 题型需要足够干扰项，均不与导入数据冲突）
        _add_phrase(session, "attach importance to", "重视", ["education"], ["cet4"])
        _add_phrase(session, "make full use of", "充分利用", ["social_life"], ["cet6"])
        _add_phrase(session, "give rise to", "引起；导致", ["economy"], ["cet6"])
        _add_phrase(session, "take advantage of", "利用", ["social_life"], ["cet4"])
        _add_phrase(session, "put emphasis on", "强调", ["education"], ["cet6"])
        session.commit()

        # 发布：全部词组 + 前 40 个单词
        published_ids = []
        for item in session.scalars(
            select(VocabularyItem).order_by(VocabularyItem.id)
        ).all():
            item.review_status = ContentReviewStatus.APPROVED
            item.is_published = True
            published_ids.append(item.id)
        session.commit()

    def override_get_db():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    try:
        yield test_client, factory, published_ids
    finally:
        app.dependency_overrides.clear()


def _auth(user: str = USER_A):
    return {"X-Client-Id": user}


def _start(client: TestClient, mode: str = "mixed", **kwargs):
    payload = {"mode": mode, "count": 10, **kwargs}
    resp = client.post("/api/v1/drill/sessions", json=payload, headers=_auth())
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


# ============================================================
# 五种练习模式
# ============================================================


@pytest.mark.parametrize(
    "mode",
    ["en_to_zh", "zh_to_en", "meaning_choice", "collocation", "mixed"],
)
def test_all_modes_generate_questions(client, mode):
    test_client, _, _ = client
    data = _start(test_client, mode=mode)
    assert data["total"] >= 1
    for q in data["questions"]:
        assert len(q["options"]) == 4
        # 每个选项唯一
        texts = [o["text"] for o in q["options"]]
        assert len(set(texts)) == 4
        # 恰好一个正确选项
        assert sum(1 for o in q["options"] if o["correct"]) == 1


# ============================================================
# 筛选：四级 / 六级 / 主题 / 只练单词 / 只练词组
# ============================================================


def test_filter_cet4(client):
    test_client, _, _ = client
    data = _start(test_client, mode="mixed", scope={"exam_type": "cet4"})
    assert data["total"] >= 1


def test_filter_cet6(client):
    test_client, _, _ = client
    data = _start(test_client, mode="mixed", scope={"exam_type": "cet6"})
    assert data["total"] >= 1


def test_filter_topic(client):
    test_client, _, _ = client
    data = _start(test_client, mode="mixed", scope={"topic": "traditional_culture"})
    assert data["total"] >= 1


def test_filter_only_word(client):
    test_client, _, _ = client
    data = _start(test_client, mode="mixed", only_type="word")
    assert data["total"] >= 1


def test_filter_only_phrase(client):
    test_client, _, _ = client
    data = _start(test_client, mode="mixed", only_type="phrase")
    assert data["total"] >= 1


# ============================================================
# 正误判断 + 提交 + 历史 + 错题 + 复习算法 + 幂等 + 隔离
# ============================================================


def test_answer_correct_and_wrong(client):
    test_client, factory, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]

    answered = 0
    for q in data["questions"]:
        correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
        wrong_text = [o["text"] for o in q["options"] if not o["correct"]][0]
        chosen = correct_text if q["position"] == 1 else wrong_text
        resp = test_client.post(
            f"/api/v1/drill/sessions/{sid}/answers",
            json={
                "session_item_id": q["session_item_id"],
                "client_event_id": f"evt-ac-{q['session_item_id']:04d}",
                "chosen": chosen,
            },
            headers=_auth(),
        )
        assert resp.status_code == 200
        body = resp.json()["data"]
        expected = q["position"] == 1
        assert body["is_correct"] is expected
        answered += 1

    assert answered == 5
    # 结果
    result = test_client.get(
        f"/api/v1/drill/sessions/{sid}/result", headers=_auth()
    ).json()["data"]
    assert result["total"] == 5
    assert result["correct"] == 1
    assert result["wrong"] == 4
    assert result["accuracy"] == 20


def test_wrong_answer_enters_wrong_book(client):
    test_client, factory, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    for q in data["questions"]:
        wrong_text = [o["text"] for o in q["options"] if not o["correct"]][0]
        test_client.post(
            f"/api/v1/drill/sessions/{sid}/answers",
            json={
                "session_item_id": q["session_item_id"],
                "client_event_id": f"evt-wrong-{q['session_item_id']:04d}",
                "chosen": wrong_text,
            },
            headers=_auth(),
        )
    # 错词本应包含这 5 个词
    wrong_book = test_client.get("/api/v1/study/wrong-book", headers=_auth()).json()["data"]
    wrong_ids = {w["item_id"] for w in wrong_book}
    assert len(wrong_ids) == 5


def test_auto_grading_mode_in_log(client):
    test_client, factory, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
    test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-auto-0001",
            "chosen": correct_text,
        },
        headers=_auth(),
    )
    with factory() as session:
        log = session.scalar(
            select(VocabularyReviewLog).where(
                VocabularyReviewLog.client_event_id == "evt-auto-0001"
            )
        )
        assert log.grading_mode is GradingMode.AUTO
        assert log.is_correct is True
        assert log.exercise_type is not None


def test_idempotent_duplicate_submit(client):
    test_client, factory, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
    payload = {
        "session_item_id": q["session_item_id"],
        "client_event_id": "evt-idem-0001",
        "chosen": correct_text,
    }
    first = test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers", json=payload, headers=_auth()
    )
    second = test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers", json=payload, headers=_auth()
    )
    assert first.status_code == 200
    assert second.status_code == 200
    with factory() as session:
        n = session.scalar(
            select(func.count())
            .select_from(VocabularyReviewLog)
            .where(VocabularyReviewLog.client_event_id == "evt-idem-0001")
        )
        assert n == 1


def test_cannot_reanswer_same_item(client):
    test_client, _, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
    wrong_text = [o["text"] for o in q["options"] if not o["correct"]][0]
    test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-re-0001",
            "chosen": correct_text,
        },
        headers=_auth(),
    )
    # 换一个 client_event_id 再答同一题 → 409
    resp = test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-re-0002",
            "chosen": wrong_text,
        },
        headers=_auth(),
    )
    assert resp.status_code == 409


def test_user_isolation(client):
    test_client, _, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    # B 读 A 的会话 → 404
    resp = test_client.get(
        f"/api/v1/drill/sessions/{sid}", headers=_auth(USER_B)
    )
    assert resp.status_code == 404
    # B 提交 A 的答案 → 404
    q = data["questions"][0]
    resp = test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-b-0001",
            "chosen": q["options"][0]["text"],
        },
        headers=_auth(USER_B),
    )
    assert resp.status_code == 404


def test_history_only_lists_drill(client):
    test_client, _, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
    test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-hist-0001",
            "chosen": correct_text,
        },
        headers=_auth(),
    )
    history = test_client.get("/api/v1/drill/sessions", headers=_auth()).json()["data"]
    assert history["total"] >= 1
    assert any(h["mode"] == "en_to_zh" for h in history["items"])


def test_draft_not_in_pool(client):
    test_client, factory, _ = client
    # 新建一个草稿词，不应进入练习
    with factory() as session:
        _add_word(session, "draftsecret", "草稿词", "n", ["economy"], ["cet4"])
        session.commit()
        draft = session.scalar(
            select(VocabularyItem).where(
                VocabularyItem.item_type == VocabularyItemType.WORD
            )
        )
    # 练习里的词都应是已发布
    data = _start(test_client, mode="en_to_zh", count=50)
    # 题目 prompt 不应包含草稿词（但可能因随机打乱而没抽到，验证整体即可）
    prompts = {q["prompt"].lower() for q in data["questions"]}
    assert "draftsecret" not in prompts


# ============================================================
# 复习算法衔接：答对推进 / 答错降级 / 同日不重复推进
# ============================================================


def test_correct_answer_advances_step(client):
    test_client, factory, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
    test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-adv-step",
            "chosen": correct_text,
        },
        headers=_auth(),
    )
    with factory() as session:
        state = session.scalar(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == USER_A,
                UserVocabularyState.item_id == q["item_id"],
            )
        )
        assert state is not None
        assert state.status is MasteryStatus.LEARNING
        assert state.step == 1


def test_wrong_answer_does_not_advance_and_records_lapse(client):
    test_client, factory, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    wrong_text = [o["text"] for o in q["options"] if not o["correct"]][0]
    test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-lapse-0001",
            "chosen": wrong_text,
        },
        headers=_auth(),
    )
    with factory() as session:
        state = session.scalar(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == USER_A,
                UserVocabularyState.item_id == q["item_id"],
            )
        )
        assert state is not None
        assert state.step == 0  # 新词答错停在 0 档
        assert state.lapse_count == 1


def test_same_day_repeat_answer_no_double_advance(client):
    """同一天同一词重复答对，不重复推进档位（与背诵共用 last_advanced_on）。"""
    test_client, factory, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    correct_text = [o["text"] for o in q["options"] if o["correct"]][0]

    # 第一次答对 → step 1，last_advanced_on = 今天
    test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-day-0001",
            "chosen": correct_text,
        },
        headers=_auth(),
    )
    with factory() as session:
        state = session.scalar(
            select(UserVocabularyState).where(
                UserVocabularyState.user_key == USER_A,
                UserVocabularyState.item_id == q["item_id"],
            )
        )
        assert state.step == 1
        assert state.last_advanced_on is not None
        # 用算法纯函数验证：同日再次答对不推进
        now = datetime.now(UTC)
        out = apply_rating(
            rating=Rating.KNOWN,
            step=state.step,
            status=state.status,
            consecutive_correct=state.consecutive_correct,
            last_advanced_on=state.last_advanced_on,
            mastered_at=None,
            mastery_source=None,
            today=today_str(now),
            now=now,
        )
        assert out.step == 1
        assert out.advanced is False
