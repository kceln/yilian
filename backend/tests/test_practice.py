"""题库与练习的接口 / 规则测试。

覆盖四类风险：
1. **来源真实性**：待核验真题不进列表、打不开详情；编造年份的题目写不进库。
2. **授权边界**：未授权的参考译文绝不下发，即使题目本身可见。
3. **练习记录**：草稿可保存、提交即冻结、多次练习互不覆盖、只能看自己的。
4. **筛选与分页**：来源 / 类型 / 年份 / 主题 / 难度 / 关键词组合，以及页码边界。
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.practice import (
    AttemptStatus,
    AuthorizationStatus,
    ExamType,
    QuestionDifficulty,
    QuestionSourceType,
    QuestionTopic,
    TranslationQuestion,
    VerificationStatus,
)
from app.services.content_validation import ContentValidationError
from tests.conftest import (
    INTERNAL_ONLY_SLUG,
    NO_REFERENCE_SLUG,
    PENDING_EXAM_SLUG,
    RESTRICTED_REF_SLUG,
    VERIFIED_EXAM_SLUG,
    build_fixture_question,
)

HEADERS = {"X-Client-Id": "test-client-aaaa-0001"}
OTHER_HEADERS = {"X-Client-Id": "test-client-bbbb-0002"}


# ============================================================
# 题目列表与来源规则
# ============================================================


def test_mock_questions_are_listed(client: TestClient) -> None:
    response = client.get("/api/v1/practice/questions", params={"page_size": 50})
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["total"] >= 12
    sources = {item["source_type"] for item in data["items"]}
    assert "mock" in sources


def test_filter_by_source_type(client: TestClient) -> None:
    response = client.get(
        "/api/v1/practice/questions",
        params={"source_type": "mock", "page_size": 50},
    )
    data = response.json()["data"]
    assert data["total"] > 0
    assert all(item["source_type"] == "mock" for item in data["items"])


def test_pending_past_exam_not_in_list(client: TestClient) -> None:
    """待核验真题不能混进正式真题列表。"""
    response = client.get(
        "/api/v1/practice/questions",
        params={"source_type": "past_exam", "page_size": 50},
    )
    data = response.json()["data"]
    slugs = [item["slug"] for item in data["items"]]
    assert PENDING_EXAM_SLUG not in slugs
    assert data["total"] == 1, "只有夹具里那一条已核验真题应当出现"
    assert slugs == [VERIFIED_EXAM_SLUG]


def test_pending_past_exam_detail_is_404(client: TestClient) -> None:
    response = client.get(f"/api/v1/practice/questions/{PENDING_EXAM_SLUG}", headers=HEADERS)
    assert response.status_code == 404


def test_verified_past_exam_exposes_year(client: TestClient) -> None:
    response = client.get(f"/api/v1/practice/questions/{VERIFIED_EXAM_SLUG}", headers=HEADERS)
    data = response.json()["data"]
    assert data["exam_year"] == 2021
    assert data["exam_session"] == "2021年6月"
    assert data["verification_label"] == "已核验"


def test_mock_questions_have_no_year(client: TestClient) -> None:
    """原创模拟题不能出现年份，否则会被误读成真题。"""
    response = client.get(
        "/api/v1/practice/questions",
        params={"source_type": "mock", "page_size": 50},
    )
    for item in response.json()["data"]["items"]:
        assert item["exam_year"] is None
        assert item["exam_session"] is None


def test_taxonomy_years_only_from_verified_exams(client: TestClient) -> None:
    data = client.get("/api/v1/practice/questions/taxonomy").json()["data"]
    assert data["years"] == [2021]
    mock_option = next(item for item in data["source_types"] if item["code"] == "mock")
    assert mock_option["count"] >= 12


def test_filter_by_year_and_exam_type(client: TestClient) -> None:
    data = client.get(
        "/api/v1/practice/questions",
        params={"exam_year": 2021, "page_size": 50},
    ).json()["data"]
    assert [item["slug"] for item in data["items"]] == [VERIFIED_EXAM_SLUG]

    cet6 = client.get(
        "/api/v1/practice/questions", params={"exam_type": "cet6", "page_size": 50}
    ).json()["data"]
    assert cet6["total"] > 0
    assert all(item["exam_type"] == "cet6" for item in cet6["items"])


def test_filter_by_topic_and_difficulty(client: TestClient) -> None:
    data = client.get(
        "/api/v1/practice/questions",
        params={"topic": "food_culture", "difficulty": "cet4_advanced", "page_size": 50},
    ).json()["data"]
    assert data["total"] >= 1
    for item in data["items"]:
        assert item["topic"] == "food_culture"
        assert item["difficulty"] == "cet4_advanced"


def test_keyword_search(client: TestClient) -> None:
    data = client.get(
        "/api/v1/practice/questions", params={"keyword": "豆腐", "page_size": 50}
    ).json()["data"]
    assert data["total"] >= 1
    assert any("豆腐" in item["title"] for item in data["items"])

    empty = client.get(
        "/api/v1/practice/questions", params={"keyword": "不存在的关键词xyz"}
    ).json()["data"]
    assert empty["total"] == 0
    assert empty["items"] == []


def test_pagination_is_disjoint(client: TestClient) -> None:
    first = client.get(
        "/api/v1/practice/questions", params={"page": 1, "page_size": 5}
    ).json()["data"]
    second = client.get(
        "/api/v1/practice/questions", params={"page": 2, "page_size": 5}
    ).json()["data"]
    assert first["pages"] >= 2
    first_ids = {item["id"] for item in first["items"]}
    second_ids = {item["id"] for item in second["items"]}
    assert first_ids.isdisjoint(second_ids)

    # 越界页返回空列表，但 total 仍是真实总数
    beyond = client.get(
        "/api/v1/practice/questions", params={"page": 999, "page_size": 5}
    ).json()["data"]
    assert beyond["items"] == []
    assert beyond["total"] == first["total"]


# ============================================================
# 授权边界
# ============================================================


def test_reference_hidden_when_translation_not_authorized(client: TestClient) -> None:
    data = client.get(f"/api/v1/practice/questions/{RESTRICTED_REF_SLUG}", headers=HEADERS).json()[
        "data"
    ]
    assert data["reference_translation"] is None
    assert data["reference_available"] is False
    assert data["reference_notice"]


def test_reference_absent_when_question_has_none(client: TestClient) -> None:
    data = client.get(f"/api/v1/practice/questions/{NO_REFERENCE_SLUG}", headers=HEADERS).json()["data"]
    assert data["reference_translation"] is None
    assert data["reference_available"] is False


def test_internal_only_question_visible_with_note(client: TestClient) -> None:
    """仅内部使用：可站内展示，但必须给出授权状态与说明。"""
    data = client.get(f"/api/v1/practice/questions/{INTERNAL_ONLY_SLUG}", headers=HEADERS).json()[
        "data"
    ]
    assert data["authorization_status"] == "internal_only"
    assert data["authorization_label"] == "仅内部使用"
    assert data["authorization_note"]


def test_authorized_mock_question_exposes_reference(client: TestClient) -> None:
    data = client.get("/api/v1/practice/questions/mock-food-tofu", headers=HEADERS).json()["data"]
    assert data["reference_available"] is True
    assert data["reference_translation"]


# ============================================================
# 写入期校验：编造的真题写不进库
# ============================================================


def test_published_unverified_exam_is_rejected(session: Session) -> None:
    question = build_fixture_question(
        slug="fixture-should-fail-1",
        title="夹具：未核验却想发布",
        verification_status=VerificationStatus.PENDING,
        verification_note=None,
    )
    session.add(question)
    with pytest.raises(ContentValidationError, match="尚未完成核验"):
        session.flush()
    session.rollback()


def test_past_exam_without_year_is_rejected(session: Session) -> None:
    question = build_fixture_question(
        slug="fixture-should-fail-2",
        title="夹具：真题没年份",
        exam_year=None,
        exam_session=None,
    )
    session.add(question)
    with pytest.raises(ContentValidationError, match="必须填写可核实的年份"):
        session.flush()
    session.rollback()


def test_verified_exam_requires_verification_note(session: Session) -> None:
    question = build_fixture_question(
        slug="fixture-should-fail-3",
        title="夹具：已核验但没依据",
        verification_note=None,
    )
    session.add(question)
    with pytest.raises(ContentValidationError, match="必须写明核验依据"):
        session.flush()
    session.rollback()


def test_mock_with_year_is_rejected(session: Session) -> None:
    question = build_fixture_question(
        slug="fixture-should-fail-4",
        title="夹具：模拟题带年份",
        source_type=QuestionSourceType.MOCK,
        exam_year=2022,
    )
    session.add(question)
    with pytest.raises(ContentValidationError, match="不允许填写考试年份"):
        session.flush()
    session.rollback()


def test_publish_without_authorization_is_rejected(session: Session) -> None:
    question = build_fixture_question(
        slug="fixture-should-fail-5",
        title="夹具：未授权想发布",
        authorization_status=AuthorizationStatus.UNAUTHORIZED,
    )
    session.add(question)
    with pytest.raises(ContentValidationError, match="不能公开展示原文"):
        session.flush()
    session.rollback()


def test_rejected_verification_cannot_publish(session: Session) -> None:
    question = build_fixture_question(
        slug="fixture-should-fail-6",
        title="夹具：核验未通过",
        verification_status=VerificationStatus.REJECTED,
    )
    session.add(question)
    with pytest.raises(ContentValidationError, match="核验未通过"):
        session.flush()
    session.rollback()


def test_short_chinese_text_is_rejected(session: Session) -> None:
    question = build_fixture_question(slug="fixture-should-fail-7", title="夹具：原文太短")
    question.chinese_text = "太短"
    session.add(question)
    with pytest.raises(ContentValidationError, match="中文原文过短"):
        session.flush()
    session.rollback()


# ============================================================
# 练习记录
# ============================================================


def test_client_id_is_required(client: TestClient) -> None:
    assert client.get("/api/v1/practice/attempts").status_code == 400
    assert client.post("/api/v1/practice/attempts", json={"question_slug": "mock-food-tofu"}).status_code == 400


def test_create_draft_and_reuse(client: TestClient) -> None:
    first = client.post(
        "/api/v1/practice/attempts",
        json={"question_slug": "mock-food-tofu", "answer_text": "First draft"},
        headers=HEADERS,
    )
    assert first.status_code == 200
    attempt = first.json()["data"]
    assert attempt["status"] == "draft"
    assert attempt["answer_text"] == "First draft"

    # 再次进入同一题：复用草稿，不新建空记录
    again = client.post(
        "/api/v1/practice/attempts",
        json={"question_slug": "mock-food-tofu"},
        headers=HEADERS,
    )
    assert again.json()["data"]["id"] == attempt["id"]
    assert again.json()["message"] == "已恢复上次未提交的草稿"


def test_save_draft_then_submit(client: TestClient) -> None:
    created = client.post(
        "/api/v1/practice/attempts", json={"question_slug": "mock-sports-tai-chi"}, headers=HEADERS
    ).json()["data"]

    saved = client.put(
        f"/api/v1/practice/attempts/{created['id']}",
        json={"answer_text": "Tai chi is slow and continuous."},
        headers=HEADERS,
    )
    assert saved.status_code == 200
    assert saved.json()["data"]["answer_char_count"] == 26

    submitted = client.post(
        f"/api/v1/practice/attempts/{created['id']}/submit",
        json={"answer_text": "Tai chi is slow and continuous."},
        headers=HEADERS,
    )
    assert submitted.status_code == 200
    body = submitted.json()["data"]
    assert body["status"] == "submitted"
    assert body["submitted_at"] is not None


def test_submit_empty_answer_is_rejected(client: TestClient) -> None:
    created = client.post(
        "/api/v1/practice/attempts", json={"question_slug": "mock-clothing-hanfu"}, headers=HEADERS
    ).json()["data"]

    blank = client.post(
        f"/api/v1/practice/attempts/{created['id']}/submit",
        json={"answer_text": "   "},
        headers=HEADERS,
    )
    assert blank.status_code == 409
    assert "译文为空" in blank.json()["message"]


def test_cannot_edit_after_submit(client: TestClient) -> None:
    created = client.post(
        "/api/v1/practice/attempts", json={"question_slug": "mock-art-calligraphy"}, headers=HEADERS
    ).json()["data"]
    client.post(
        f"/api/v1/practice/attempts/{created['id']}/submit",
        json={"answer_text": "Calligraphy carries the writer's temperament."},
        headers=HEADERS,
    )

    edit = client.put(
        f"/api/v1/practice/attempts/{created['id']}",
        json={"answer_text": "changed"},
        headers=HEADERS,
    )
    assert edit.status_code == 409

    again = client.post(
        f"/api/v1/practice/attempts/{created['id']}/submit",
        json={"answer_text": "again"},
        headers=HEADERS,
    )
    assert again.status_code == 409


def test_multiple_attempts_do_not_overwrite(client: TestClient) -> None:
    slug = "mock-literature-tang-poetry"
    first = client.post(
        "/api/v1/practice/attempts", json={"question_slug": slug}, headers=HEADERS
    ).json()["data"]
    client.post(
        f"/api/v1/practice/attempts/{first['id']}/submit",
        json={"answer_text": "First answer about Tang poetry."},
        headers=HEADERS,
    )

    second = client.post(
        "/api/v1/practice/attempts", json={"question_slug": slug}, headers=HEADERS
    ).json()["data"]
    assert second["id"] != first["id"]
    client.post(
        f"/api/v1/practice/attempts/{second['id']}/submit",
        json={"answer_text": "Second answer, a new attempt."},
        headers=HEADERS,
    )

    first_detail = client.get(f"/api/v1/practice/attempts/{first['id']}", headers=HEADERS).json()[
        "data"
    ]
    second_detail = client.get(f"/api/v1/practice/attempts/{second['id']}", headers=HEADERS).json()[
        "data"
    ]
    assert first_detail["attempt"]["answer_text"] == "First answer about Tang poetry."
    assert second_detail["attempt"]["answer_text"] == "Second answer, a new attempt."


def test_attempts_are_scoped_to_client(client: TestClient) -> None:
    created = client.post(
        "/api/v1/practice/attempts", json={"question_slug": "mock-education-village-teacher"}, headers=HEADERS
    ).json()["data"]

    mine = client.get("/api/v1/practice/attempts", headers=HEADERS).json()["data"]
    assert any(item["id"] == created["id"] for item in mine["items"])

    others = client.get("/api/v1/practice/attempts", headers=OTHER_HEADERS).json()["data"]
    assert all(item["id"] != created["id"] for item in others["items"])

    assert (
        client.get(f"/api/v1/practice/attempts/{created['id']}", headers=OTHER_HEADERS).status_code
        == 404
    )


def test_attempt_list_status_filter(client: TestClient) -> None:
    created = client.post(
        "/api/v1/practice/attempts", json={"question_slug": "mock-tourism-west-lake"}, headers=HEADERS
    ).json()["data"]
    client.post(
        f"/api/v1/practice/attempts/{created['id']}/submit",
        json={"answer_text": "West Lake is surrounded by hills."},
        headers=HEADERS,
    )

    submitted = client.get(
        "/api/v1/practice/attempts", params={"status": "submitted"}, headers=HEADERS
    ).json()["data"]
    assert all(item["status"] == "submitted" for item in submitted["items"])

    drafts = client.get(
        "/api/v1/practice/attempts", params={"status": "draft"}, headers=HEADERS
    ).json()["data"]
    assert all(item["status"] == "draft" for item in drafts["items"])


def test_attempt_detail_hides_reference_without_authorization(client: TestClient) -> None:
    created = client.post(
        "/api/v1/practice/attempts", json={"question_slug": RESTRICTED_REF_SLUG}, headers=HEADERS
    ).json()["data"]
    client.post(
        f"/api/v1/practice/attempts/{created['id']}/submit",
        json={"answer_text": "Some answer."},
        headers=HEADERS,
    )
    data = client.get(f"/api/v1/practice/attempts/{created['id']}", headers=HEADERS).json()["data"]
    assert data["reference_translation"] is None
    assert data["reference_available"] is False
    assert "未获得展示授权" in (data["reference_notice"] or "")


# ============================================================
# 题库首页统计
# ============================================================


def test_overview_counts_come_from_database(client: TestClient) -> None:
    data = client.get("/api/v1/practice/overview", headers=HEADERS).json()["data"]
    counts = data["counts"]

    assert counts["total_questions"] >= 13
    assert counts["mock"] >= 12
    assert counts["past_exam"] == 1
    assert counts["pending_verification"] == 1
    assert counts["internal_only"] == 1
    assert counts["attempts_total"] >= counts["attempts_submitted"]

    # 推荐题目都应是可见题目
    assert len(data["recommended"]) <= 4
    visible = client.get(
        "/api/v1/practice/questions", params={"page_size": 50}
    ).json()["data"]
    visible_ids = {item["id"] for item in visible["items"]}
    assert all(item["id"] in visible_ids for item in data["recommended"])


def test_detail_reports_active_draft_and_attempt_count(client: TestClient) -> None:
    slug = "mock-philosophy-doctrine-of-mean"
    created = client.post(
        "/api/v1/practice/attempts", json={"question_slug": slug, "answer_text": "draft body"}, headers=HEADERS
    ).json()["data"]

    data = client.get(f"/api/v1/practice/questions/{slug}", headers=HEADERS).json()["data"]
    assert data["active_attempt"]["id"] == created["id"]
    assert data["active_attempt"]["answer_text"] == "draft body"
    assert data["my_attempt_count"] >= 1
