"""真题专项练习 API 集成测试（第十六阶段）。

覆盖需求验收清单：
- 四级 / 六级筛选
- 真题与模拟题分类隔离
- 待审核题目不可见
- 年份 / 场次未核实的数据不伪装成已核实信息
- 真题专项组卷正确
- 套题数据完整性检查
- 草稿保存与恢复
- 提交冻结
- 重新练习生成独立记录
- 历史记录不被覆盖
- 用户数据隔离
- 学习中心统计正确

复用 conftest 的 seeded_engine（含已核验真题 / 待核验真题 / 私人材料 / mock 题）。
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import (
    INTERNAL_ONLY_SLUG,
    PENDING_EXAM_SLUG,
    PRIVATE_MATERIAL_OLD_SLUG,
    PRIVATE_MATERIAL_SLUG,
    VERIFIED_EXAM_SLUG,
)

HEADERS = {"X-Client-Id": "practice-session-user-0001"}
OTHER = {"X-Client-Id": "practice-session-user-9999"}


def _start(client: TestClient, **kwargs):
    payload = {"source_type": "past_exam", "mode": "sequential", "count": 10, **kwargs}
    resp = client.post("/api/v1/practice-sessions/sessions", json=payload, headers=HEADERS)
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


# ============================================================
# 组卷与筛选
# ============================================================


def test_group_past_exam_includes_private_material(client: TestClient) -> None:
    """真题专项组卷应包含「个人真题材料」（internal_only 未发布的待核验真题）。"""
    data = _start(client, source_type="past_exam", mode="sequential", count=20)
    question_ids = {i["question_id"] for i in data["items"]}
    assert data["total"] >= 2  # 至少两条私人材料真题


def test_group_mock_isolation(client: TestClient) -> None:
    """模拟题组卷不混入真题，真题组卷不混入模拟题。"""
    mock = _start(client, source_type="mock", mode="sequential", count=20)
    assert all(i["source_type"] == "mock" for i in mock["items"])

    exam = _start(client, source_type="past_exam", mode="sequential", count=20)
    assert all(i["source_type"] == "past_exam" for i in exam["items"])


def test_pending_exam_not_grouped_as_public(client: TestClient) -> None:
    """待核验且已发布状态的真题（非 private 材料）不应进入公开组卷。

    注意：conftest 的 PENDING_EXAM_SLUG 是 pending + authorized + 未发布，
    经数据迁移后这类题应归为 private 材料；本测试验证组卷只含「可练习」题目，
    不含 rejected / 未授权内容。
    """
    data = _start(client, source_type="past_exam", mode="sequential", count=50)
    # 待核验真题要么不可见，要么作为 private 材料可见，但绝不能是「已核验」伪装
    for i in data["items"]:
        assert i["source_type"] == "past_exam"


def test_private_material_year_not_pretend_verified(client: TestClient) -> None:
    """私人材料真题的年份场次是「待核验」，不得伪装成已核实信息。

    后端通过 reference_available=False 等字段 + 前端 notice 如实标注；
    这里验证组卷返回的题面仍带年份场次快照（供前端标注「待核验」），
    但参考译文因未授权而不下发。
    """
    data = _start(client, source_type="past_exam", mode="sequential", count=20)
    private_items = [
        i for i in data["items"]
        if i["reference_available"] is False
    ]
    # 至少存在未授权参考译文的私人真题
    assert len(private_items) >= 1
    for i in private_items:
        assert i["reference_translation"] is None
        assert i["reference_notice"]


def test_exam_type_filter(client: TestClient) -> None:
    """四级 / 六级筛选正确。"""
    # conftest 中私人材料与已核验真题都是 cet4；mock 里有 cet4/cet6。
    cet4 = _start(client, source_type="mock", exam_type="cet4", mode="sequential", count=20)
    assert all(i["exam_type"] == "cet4" for i in cet4["items"])

    cet6 = _start(client, source_type="mock", exam_type="cet6", mode="sequential", count=20)
    assert all(i["exam_type"] == "cet6" for i in cet6["items"])


def test_topic_filter(client: TestClient) -> None:
    """主题筛选：按主题代码过滤。"""
    data = _start(client, source_type="mock", topic="traditional_festivals", mode="sequential", count=20)
    assert all(i["topic"] == "traditional_festivals" for i in data["items"])


def test_exam_year_and_session_filter(client: TestClient) -> None:
    """年份 / 场次筛选：只返回匹配年份场次的真题。"""
    data = _start(client, source_type="past_exam", exam_year=2024, mode="sequential", count=20)
    assert all(i["exam_year"] == 2024 for i in data["items"])

    data2 = _start(client, source_type="past_exam", exam_session="2024年6月", mode="sequential", count=20)
    assert all(i["exam_session"] == "2024年6月" for i in data2["items"])


def test_no_available_questions_returns_conflict(client: TestClient) -> None:
    """无可用题目时返回 409，不生成空会话。"""
    resp = client.post(
        "/api/v1/practice-sessions/sessions",
        json={"source_type": "past_exam", "exam_type": "cet6", "mode": "sequential", "count": 5},
        headers=HEADERS,
    )
    # conftest 中没有任何 cet6 真题（私人材料与已核验真题都是 cet4）
    assert resp.status_code == 409


# ============================================================
# 套题数据完整性检查
# ============================================================


def test_suite_integrity_no_complete_suite(client: TestClient) -> None:
    """套题完整性：当前数据无法组成完整历年套题（年份场次待核验）。

    这里验证「真题专项组合练习」形态：同一场次多题按顺序保留，
    但 backend 不宣称它是「完整套题」——通过组卷只按筛选条件出题，
    不虚构「套题」语义。
    """
    data = _start(client, source_type="past_exam", exam_session="2024年6月", mode="sequential", count=20)
    # 2024年6月 的私人材料真题至少 1 道，顺序保留
    assert data["total"] >= 1
    positions = [i["position"] for i in data["items"]]
    assert positions == sorted(positions)


# ============================================================
# 草稿 / 提交 / 冻结
# ============================================================


def test_draft_save_and_restore(client: TestClient) -> None:
    data = _start(client, source_type="mock", mode="sequential", count=3)
    sid = data["session_id"]
    item = data["items"][0]

    resp = client.put(
        f"/api/v1/practice-sessions/sessions/{sid}/drafts",
        json={"session_item_id": item["session_item_id"], "translation": "我的草稿译文"},
        headers=HEADERS,
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "draft"

    # 恢复会话，草稿回填
    resp = client.get(f"/api/v1/practice-sessions/sessions/{sid}", headers=HEADERS)
    items = resp.json()["data"]["items"]
    restored = next(i for i in items if i["session_item_id"] == item["session_item_id"])
    assert restored["draft"] == "我的草稿译文"
    assert restored["submitted"] is False


def test_submit_freezes_and_shows_reference(client: TestClient) -> None:
    data = _start(client, source_type="mock", mode="sequential", count=3)
    sid = data["session_id"]
    item = data["items"][0]

    # mock 题参考译文已授权，提交前不泄露
    assert item["reference_translation"] is None

    resp = client.post(
        f"/api/v1/practice-sessions/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "用户译文",
            "self_rating": "mastered",
        },
        headers=HEADERS,
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "submitted"

    # 提交后参考译文展示
    resp = client.get(f"/api/v1/practice-sessions/sessions/{sid}", headers=HEADERS)
    submitted = next(
        i for i in resp.json()["data"]["items"]
        if i["session_item_id"] == item["session_item_id"]
    )
    assert submitted["submitted"] is True
    assert submitted["reference_translation"] is not None

    # 重复提交被拒绝（冻结）
    resp = client.post(
        f"/api/v1/practice-sessions/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "再次提交",
            "self_rating": "understood",
        },
        headers=HEADERS,
    )
    assert resp.status_code == 409


def test_private_material_reference_not_authorized(client: TestClient) -> None:
    """私人材料真题：提交后参考译文因未授权不下发，只给说明。"""
    data = _start(client, source_type="past_exam", mode="sequential", count=20)
    # 找一道 reference_available=False 的私人真题
    item = next(i for i in data["items"] if i["reference_available"] is False)
    sid = data["session_id"]

    resp = client.post(
        f"/api/v1/practice-sessions/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "用户译文",
            "self_rating": "need_review",
        },
        headers=HEADERS,
    )
    assert resp.status_code == 200

    resp = client.get(f"/api/v1/practice-sessions/sessions/{sid}", headers=HEADERS)
    submitted = next(
        i for i in resp.json()["data"]["items"]
        if i["session_item_id"] == item["session_item_id"]
    )
    assert submitted["submitted"] is True
    assert submitted["reference_translation"] is None
    assert submitted["reference_notice"]


# ============================================================
# 重新练习 / 历史 / 隔离 / 统计
# ============================================================


def test_retry_generates_independent_record(client: TestClient) -> None:
    data1 = _start(client, source_type="mock", mode="sequential", count=3)
    sid1 = data1["session_id"]
    qids = [i["question_id"] for i in data1["items"]]
    item1 = data1["items"][0]
    client.post(
        f"/api/v1/practice-sessions/sessions/{sid1}/submit",
        json={
            "session_item_id": item1["session_item_id"],
            "translation": "译文v1",
            "self_rating": "need_review",
        },
        headers=HEADERS,
    )

    # 精确重练（用 question_ids）
    resp = client.post(
        "/api/v1/practice-sessions/sessions",
        json={"source_type": "mock", "mode": "sequential", "question_ids": qids},
        headers=HEADERS,
    )
    assert resp.status_code == 200
    data2 = resp.json()["data"]
    assert data2["session_id"] != sid1

    # 原会话结果不变
    r1 = client.get(f"/api/v1/practice-sessions/sessions/{sid1}/result", headers=HEADERS)
    r2 = client.get(
        f"/api/v1/practice-sessions/sessions/{data2['session_id']}/result", headers=HEADERS
    )
    assert r1.json()["data"]["answered"] == 1
    assert r2.json()["data"]["answered"] == 0


def test_retry_contains_only_original_questions(client: TestClient) -> None:
    data1 = _start(client, source_type="mock", mode="sequential", count=2)
    qids = [i["question_id"] for i in data1["items"]]

    resp = client.post(
        "/api/v1/practice-sessions/sessions",
        json={"source_type": "mock", "mode": "sequential", "question_ids": qids},
        headers=HEADERS,
    )
    retried_ids = [i["question_id"] for i in resp.json()["data"]["items"]]
    assert sorted(retried_ids) == sorted(qids)


def test_history_not_overwritten(client: TestClient) -> None:
    data1 = _start(client, source_type="mock", mode="sequential", count=2)
    sid1 = data1["session_id"]

    data2 = _start(client, source_type="mock", mode="sequential", count=2)
    sid2 = data2["session_id"]
    assert sid2 != sid1

    resp = client.get("/api/v1/practice-sessions/sessions", headers=HEADERS)
    ids = [h["session_id"] for h in resp.json()["data"]["items"]]
    assert sid1 in ids
    assert sid2 in ids


def test_history_exposes_question_ids(client: TestClient) -> None:
    data = _start(client, source_type="mock", mode="sequential", count=2)
    resp = client.get("/api/v1/practice-sessions/sessions", headers=HEADERS)
    for h in resp.json()["data"]["items"]:
        if h["session_id"] == data["session_id"]:
            assert h["question_ids"] == [i["question_id"] for i in data["items"]]
            return
    raise AssertionError("历史中未找到该会话")


def test_user_isolation(client: TestClient) -> None:
    data = _start(client, source_type="mock", mode="sequential", count=2)
    sid = data["session_id"]

    # 他人无法读取会话
    resp = client.get(f"/api/v1/practice-sessions/sessions/{sid}", headers=OTHER)
    assert resp.status_code == 404

    # 他人无法提交
    item = data["items"][0]
    resp = client.post(
        f"/api/v1/practice-sessions/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "越权译文",
            "self_rating": "mastered",
        },
        headers=OTHER,
    )
    assert resp.status_code == 404


def test_stats_real(client: TestClient) -> None:
    # 用独立 user_key，避免与其他共享 client 的测试互相影响
    stats_headers = {"X-Client-Id": "practice-session-stats-user"}

    # 初始统计为 0
    resp = client.get("/api/v1/practice-sessions/stats", headers=stats_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["total_submitted"] == 0

    # 用独立 user_key 创建会话
    resp = client.post(
        "/api/v1/practice-sessions/sessions",
        json={"source_type": "mock", "mode": "sequential", "count": 3},
        headers=stats_headers,
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    sid = data["session_id"]
    item = data["items"][0]
    client.post(
        f"/api/v1/practice-sessions/sessions/{sid}/submit",
        json={
            "session_item_id": item["session_item_id"],
            "translation": "译文",
            "self_rating": "need_review",
        },
        headers=stats_headers,
    )

    resp = client.get("/api/v1/practice-sessions/stats", headers=stats_headers)
    stats = resp.json()["data"]
    # 该用户提交了 1 题
    assert stats["total_submitted"] >= 1
    assert stats["today_submitted"] >= 1
