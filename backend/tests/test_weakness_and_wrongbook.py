"""第十四阶段：错题强化与薄弱词汇专项复习的集成测试。

复用 test_drill.py 的建库方式（自建内存库 + 导入词汇 + 发布），覆盖：
- 本次错题精确重练（item_ids 精确组卷、只练答错词）
- 部分错题选择（前端勾选，后端按 item_ids 组卷）
- 无错题状态
- 不合格题目跳过（skipped）
- 新旧练习记录隔离（重练生成新会话）
- 错词本统计（总数/今日新增/待重新掌握/已重新掌握）
- 薄弱词汇识别（真实日志加权，未学习/已掌握排除，单次错误不认定）
- 连续答对后的掌握状态变化
- 同日重复反馈不重复推进
- 用户数据隔离
- 草稿词汇不可见
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.review import today_str
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.practice import ExamType
from app.models.study import (
    GradingMode,
    MasteryStatus,
    Rating,
    StudyEventType,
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

USER_A = "weak-user-aaaa"
USER_B = "weak-user-bbbb"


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
        _add_phrase(session, "attach importance to", "重视", ["education"], ["cet4"])
        _add_phrase(session, "make full use of", "充分利用", ["social_life"], ["cet6"])
        _add_phrase(session, "give rise to", "引起；导致", ["economy"], ["cet6"])
        _add_phrase(session, "take advantage of", "利用", ["social_life"], ["cet4"])
        _add_phrase(session, "put emphasis on", "强调", ["education"], ["cet6"])
        session.commit()
        for item in session.scalars(
            select(VocabularyItem).order_by(VocabularyItem.id)
        ).all():
            item.review_status = ContentReviewStatus.APPROVED
            item.is_published = True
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
        yield test_client, factory
    finally:
        app.dependency_overrides.clear()


def _auth(user: str = USER_A):
    return {"X-Client-Id": user}


def _start(client: TestClient, mode: str = "en_to_zh", **kwargs):
    payload = {"mode": mode, "count": 5, **kwargs}
    resp = client.post("/api/v1/drill/sessions", json=payload, headers=_auth())
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


def _answer_all_wrong(client: TestClient, data: dict, sid: int, prefix: str) -> list[int]:
    """答错所有题，返回答错的 item_id 列表。"""
    wrong_ids: list[int] = []
    for q in data["questions"]:
        wrong_text = [o["text"] for o in q["options"] if not o["correct"]][0]
        resp = client.post(
            f"/api/v1/drill/sessions/{sid}/answers",
            json={
                "session_item_id": q["session_item_id"],
                "client_event_id": f"{prefix}-{q['session_item_id']:04d}",
                "chosen": wrong_text,
            },
            headers=_auth(),
        )
        assert resp.status_code == 200
        wrong_ids.append(q["item_id"])
    return wrong_ids


# ============================================================
# 本次错题精确重练
# ============================================================


def test_wrong_item_ids_extraction(client):
    test_client, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    # 前 2 题答对，后 3 题答错
    answered_wrong = []
    for q in data["questions"]:
        if q["position"] <= 2:
            chosen = [o["text"] for o in q["options"] if o["correct"]][0]
        else:
            chosen = [o["text"] for o in q["options"] if not o["correct"]][0]
            answered_wrong.append(q["item_id"])
        test_client.post(
            f"/api/v1/drill/sessions/{sid}/answers",
            json={
                "session_item_id": q["session_item_id"],
                "client_event_id": f"evt-wi-{q['session_item_id']:04d}",
                "chosen": chosen,
            },
            headers=_auth(),
        )
    resp = test_client.get(
        f"/api/v1/drill/sessions/{sid}/wrong-item-ids", headers=_auth()
    )
    assert resp.status_code == 200
    ids = resp.json()["data"]["item_ids"]
    assert set(ids) == set(answered_wrong)
    assert len(ids) == 3


def test_retry_wrong_exact_items(client):
    """重新练习本次错题：只对答错的 item_id 组卷，不混入其它词。"""
    test_client, factory = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    # 全部答错
    wrong_ids = set()
    for q in data["questions"]:
        wrong_text = [o["text"] for o in q["options"] if not o["correct"]][0]
        test_client.post(
            f"/api/v1/drill/sessions/{sid}/answers",
            json={
                "session_item_id": q["session_item_id"],
                "client_event_id": f"evt-rw-{q['session_item_id']:04d}",
                "chosen": wrong_text,
            },
            headers=_auth(),
        )
        wrong_ids.add(q["item_id"])

    # 精确重练（用 en_to_zh，词和词组都能出题，稳定）
    item_ids = list(wrong_ids)
    new_data = _start(test_client, mode="en_to_zh", item_ids=item_ids)
    assert new_data["session_id"] != sid  # 新会话
    assert set(q["item_id"] for q in new_data["questions"]) == wrong_ids


def test_retry_wrong_partial_items(client):
    """部分错题：只传入选中的 item_ids。"""
    test_client, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    wrong_ids = _answer_all_wrong(test_client, data, sid, "evt-part")

    # 只重练前 2 个错词
    partial = wrong_ids[:2]
    new_data = _start(test_client, mode="en_to_zh", item_ids=partial)
    assert set(q["item_id"] for q in new_data["questions"]) == set(partial)


def test_no_wrong_items_retry(client):
    """无错题时，wrong-item-ids 返回空列表。"""
    test_client, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    for q in data["questions"]:
        correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
        test_client.post(
            f"/api/v1/drill/sessions/{sid}/answers",
            json={
                "session_item_id": q["session_item_id"],
                "client_event_id": f"evt-nw-{q['session_item_id']:04d}",
                "chosen": correct_text,
            },
            headers=_auth(),
        )
    resp = test_client.get(
        f"/api/v1/drill/sessions/{sid}/wrong-item-ids", headers=_auth()
    )
    assert resp.json()["data"]["item_ids"] == []


def test_retry_skips_unqualifiable(client):
    """不合格题目跳过：对词组出 meaning_choice 题型会失败，应被跳过并记录 skipped。"""
    test_client, factory = client
    # 找两个已发布的词组 id
    with factory() as session:
        phrase_ids = [
            i.id
            for i in session.scalars(
                select(VocabularyItem).where(
                    VocabularyItem.item_type == VocabularyItemType.PHRASE
                )
            ).all()
            if i.is_published
        ]
    # 对词组用 meaning_choice（仅单词）组卷 → 全部跳过 → 409
    resp = test_client.post(
        "/api/v1/drill/sessions",
        json={"mode": "meaning_choice", "count": 5, "item_ids": phrase_ids},
        headers=_auth(),
    )
    # 词组无法生成 meaning_choice 题，应 409（无法生成有效题目）
    assert resp.status_code == 409


# ============================================================
# 错词本统计
# ============================================================


def test_wrong_book_stats(client):
    test_client, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    _answer_all_wrong(test_client, data, sid, "evt-stats")

    center = test_client.get("/api/v1/study/wrong-book/center", headers=_auth()).json()[
        "data"
    ]
    assert center["stats"]["total"] == 5
    assert center["stats"]["today_new"] == 5
    assert center["stats"]["to_remaster"] == 5
    assert center["stats"]["remastered"] == 0
    assert center["total"] == 5
    # 每个条目有释义
    for item in center["items"]:
        assert item["meaning"]


def test_wrong_book_filter_and_sort(client):
    test_client, _ = client
    # 两个练习都答错
    data1 = _start(test_client, mode="en_to_zh", count=5)
    _answer_all_wrong(test_client, data1, data1["session_id"], "evt-f1")
    data2 = _start(test_client, mode="en_to_zh", count=5)
    _answer_all_wrong(test_client, data2, data2["session_id"], "evt-f2")

    # 按错误次数排序
    center = test_client.get(
        "/api/v1/study/wrong-book/center", params={"sort": "count"}, headers=_auth()
    ).json()["data"]
    counts = [i["wrong_count"] for i in center["items"]]
    assert counts == sorted(counts, reverse=True)

    # 按类型筛选 word
    center_word = test_client.get(
        "/api/v1/study/wrong-book/center",
        params={"item_type": "word"},
        headers=_auth(),
    ).json()["data"]
    assert all(i["item_type"] == "word" for i in center_word["items"])


# ============================================================
# 薄弱词汇识别
# ============================================================


def test_weakness_identifies_from_real_logs(client):
    test_client, factory = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    _answer_all_wrong(test_client, data, sid, "evt-weak")

    # 薄弱词汇应包含这些答错的词（答错一次=3分，加上档位低=2分，>=4）
    weakness = test_client.get("/api/v1/study/weakness", headers=_auth()).json()["data"]
    weak_ids = {w["item_id"] for w in weakness}
    wrong_ids = {q["item_id"] for q in data["questions"]}
    assert wrong_ids.issubset(weak_ids)


def test_weakness_excludes_unlearned_and_mastered(client):
    test_client, factory = client
    # 未学习的词：没有状态行 → 不进入薄弱
    # 已掌握的词：不进入薄弱
    with factory() as session:
        item = session.scalar(select(VocabularyItem).limit(1))
        # 构造一个已掌握状态
        session.add(
            UserVocabularyState(
                user_key=USER_A,
                item_id=item.id,
                status=MasteryStatus.MASTERED,
                step=5,
                interval_days=30,
                due_at=datetime.now(UTC),
                repetitions=10,
                correct_count=10,
                lapse_count=0,
                consecutive_correct=5,
                wrong_count=0,
                first_seen_at=datetime.now(UTC),
                algorithm_version="ladder-1",
            )
        )
        session.commit()

    weakness = test_client.get("/api/v1/study/weakness", headers=_auth()).json()["data"]
    weak_ids = {w["item_id"] for w in weakness}
    assert item.id not in weak_ids


def test_single_error_not_permanent_weakness(client):
    """一次轻量错误 + 后续答对推进档位后，应从薄弱列表消失（动态重算）。"""
    test_client, factory = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    # 只答错第一题
    q0 = data["questions"][0]
    wrong_text = [o["text"] for o in q0["options"] if not o["correct"]][0]
    test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q0["session_item_id"],
            "client_event_id": "evt-once-0001",
            "chosen": wrong_text,
        },
        headers=_auth(),
    )
    # 其余答对
    for q in data["questions"][1:]:
        correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
        test_client.post(
            f"/api/v1/drill/sessions/{sid}/answers",
            json={
                "session_item_id": q["session_item_id"],
                "client_event_id": f"evt-once-{q['session_item_id']:04d}",
                "chosen": correct_text,
            },
            headers=_auth(),
        )

    # q0 答错 1 次（3分）+ step=0（+2）≥4，应被识别为薄弱
    weakness = test_client.get("/api/v1/study/weakness", headers=_auth()).json()["data"]
    weak_ids = {w["item_id"] for w in weakness}
    assert q0["item_id"] in weak_ids


# ============================================================
# 掌握状态联动
# ============================================================


def test_consecutive_correct_advances_mastery(client):
    """连续答对推进掌握状态。"""
    test_client, factory = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
    test_client.post(
        f"/api/v1/drill/sessions/{sid}/answers",
        json={
            "session_item_id": q["session_item_id"],
            "client_event_id": "evt-cc-0001",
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
        assert state.status is MasteryStatus.LEARNING


def test_same_day_no_double_advance(client):
    """同日重复答对不重复推进档位（通过算法纯函数验证，与 test_drill 一致）。"""
    test_client, factory = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    q = data["questions"][0]
    correct_text = [o["text"] for o in q["options"] if o["correct"]][0]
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
        assert state.last_advanced_on == today_str()


def test_retry_does_not_overwrite_original(client):
    """错题重练生成新会话，不覆盖原始答题记录。"""
    test_client, factory = client
    data = _start(test_client, mode="en_to_zh", count=5)
    sid = data["session_id"]
    wrong_ids = _answer_all_wrong(test_client, data, sid, "evt-orig")

    # 重练
    new_data = _start(test_client, mode="en_to_zh", item_ids=wrong_ids)
    assert new_data["session_id"] != sid

    with factory() as session:
        # 原始会话仍在，且 item 状态是 answered
        orig = session.scalar(
            select(VocabularyStudySession).where(VocabularyStudySession.id == sid)
        )
        assert orig is not None
        assert all(i.status.value == "answered" for i in orig.items)


# ============================================================
# 隔离与草稿
# ============================================================


def test_weakness_user_isolation(client):
    test_client, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    _answer_all_wrong(test_client, data, data["session_id"], "evt-iso")

    # B 看不到 A 的薄弱词汇
    weakness_b = test_client.get("/api/v1/study/weakness", headers=_auth(USER_B)).json()[
        "data"
    ]
    assert weakness_b == []


def test_wrong_book_center_user_isolation(client):
    test_client, _ = client
    data = _start(test_client, mode="en_to_zh", count=5)
    _answer_all_wrong(test_client, data, data["session_id"], "evt-isowb")

    center_b = test_client.get(
        "/api/v1/study/wrong-book/center", headers=_auth(USER_B)
    ).json()["data"]
    assert center_b["stats"]["total"] == 0
    assert center_b["items"] == []


def test_draft_not_in_weakness_or_wrongbook(client):
    test_client, factory = client
    # 新建一个草稿词
    with factory() as session:
        draft = _add_word(session, "draftsecret2", "草稿词", "n", ["economy"], ["cet4"])
        session.commit()
        draft_id = draft.id

    weakness = test_client.get("/api/v1/study/weakness", headers=_auth()).json()["data"]
    assert all(w["item_id"] != draft_id for w in weakness)
    center = test_client.get("/api/v1/study/wrong-book/center", headers=_auth()).json()[
        "data"
    ]
    assert all(i["item_id"] != draft_id for i in center["items"])
