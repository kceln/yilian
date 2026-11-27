"""私人练习材料的隔离测试。

这批材料（用户自行提供的第三方整理真题）与公开题库的关系是本文件要锁死的东西：

1. 公开路径永远看不到它们——列表、详情、统计、年份筛选都不行；
2. 私人入口能看到，但只能看到原文，参考译文不下发；
3. 能正常练习、提交，不需要为了「私人」再造一套练习逻辑；
4. 已发布但标 internal_only 的教材练习不会被误算成私人材料。

第 4 条是容易写错的地方：一开始用「authorization_status == internal_only」
当唯一判据，结果把公开列表里的教材练习也拉进了私人入口。所以这里专门有一条
用例守着「私人材料 = internal_only 且未发布」。
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import (
    INTERNAL_ONLY_SLUG,
    PRIVATE_MATERIAL_OLD_SLUG,
    PRIVATE_MATERIAL_SLUG,
    VERIFIED_EXAM_SLUG,
)

HEADERS = {"X-Client-Id": "private-client-cccc-001"}

PRIVATE_TEXT = "这是一段用于自动化测试的中文原文，长度足够通过校验，且不代表任何真实考题。"


# ============================================================
# 公开路径的隔离
# ============================================================


def test_private_material_not_in_public_list(client: TestClient) -> None:
    response = client.get("/api/v1/practice/questions?page_size=50", headers=HEADERS)
    assert response.status_code == 200
    slugs = [item["slug"] for item in response.json()["data"]["items"]]
    assert PRIVATE_MATERIAL_SLUG not in slugs
    assert PRIVATE_MATERIAL_OLD_SLUG not in slugs


def test_private_material_detail_is_404_on_public_route(client: TestClient) -> None:
    response = client.get(
        f"/api/v1/practice/questions/{PRIVATE_MATERIAL_SLUG}", headers=HEADERS
    )
    assert response.status_code == 404
    assert response.json()["code"] == 404


def test_private_material_not_counted_in_overview(client: TestClient) -> None:
    """统计数字必须只反映公开题库，否则首页会显示「题库有 35 道题」但列表只有 12 道。"""
    response = client.get("/api/v1/practice/overview", headers=HEADERS)
    assert response.status_code == 200
    data = response.json()["data"]

    listed = client.get("/api/v1/practice/questions?page_size=50", headers=HEADERS)
    assert data["counts"]["total_questions"] == listed.json()["data"]["total"]
    # 私人材料不计入「待核验」与「仅内部使用」这两个健康度指标：
    # 夹具里另一条待核验真题（未标 internal_only）应该仍然算 1 条，
    # 两条私人材料若被误计入就会变成 3。
    assert data["counts"]["pending_verification"] == 1
    assert data["counts"]["internal_only"] == 1


def test_private_material_year_not_offered_as_filter(client: TestClient) -> None:
    """私人材料标了 2024 年，但年份筛选里不该出现——那是公开题的属性。"""
    response = client.get("/api/v1/practice/questions/taxonomy", headers=HEADERS)
    assert response.status_code == 200
    years = response.json()["data"]["years"]
    assert 2024 not in years


# ============================================================
# 私人入口
# ============================================================


def test_private_list_returns_notice_and_items(client: TestClient) -> None:
    response = client.get("/api/v1/practice/private/questions", headers=HEADERS)
    assert response.status_code == 200
    data = response.json()["data"]

    assert data["total"] == 2
    assert data["notice"]["heading"] == "私人练习材料"
    assert len(data["notice"]["paragraphs"]) >= 3
    # 声明里必须同时出现「未核验」与「不公开」两层意思，缺一层就是误导
    blob = "".join(data["notice"]["paragraphs"])
    assert "未经官方核验" in blob
    assert "不进入公开题库" in blob


def test_private_list_is_sorted_by_session_desc(client: TestClient) -> None:
    response = client.get("/api/v1/practice/private/questions", headers=HEADERS)
    slugs = [item["slug"] for item in response.json()["data"]["items"]]
    # 2024年6月 在 2023年3月 之前
    assert slugs.index(PRIVATE_MATERIAL_SLUG) < slugs.index(PRIVATE_MATERIAL_OLD_SLUG)


def test_published_internal_only_stays_out_of_private_list(client: TestClient) -> None:
    """已发布的 internal_only 教材练习属于公开列表，不是私人材料。"""
    response = client.get("/api/v1/practice/private/questions", headers=HEADERS)
    slugs = [item["slug"] for item in response.json()["data"]["items"]]
    assert INTERNAL_ONLY_SLUG not in slugs

    public = client.get("/api/v1/practice/questions?page_size=50", headers=HEADERS)
    public_slugs = [item["slug"] for item in public.json()["data"]["items"]]
    assert INTERNAL_ONLY_SLUG in public_slugs


def test_private_detail_hides_unauthorized_reference(client: TestClient) -> None:
    response = client.get(
        f"/api/v1/practice/private/questions/{PRIVATE_MATERIAL_SLUG}", headers=HEADERS
    )
    assert response.status_code == 200
    question = response.json()["data"]["question"]

    assert question["chinese_text"] == PRIVATE_TEXT
    assert question["reference_translation"] is None
    assert question["reference_available"] is False
    assert question["reference_notice"]
    # 详情里应带出核验与授权状态，让前端能如实标注
    assert question["verification_status"] == "pending"
    assert question["authorization_status"] == "internal_only"


def test_private_detail_404_for_published_question(client: TestClient) -> None:
    """反向隔离：公开题不能从私人入口读到，两条路径不互通。"""
    response = client.get(
        f"/api/v1/practice/private/questions/{VERIFIED_EXAM_SLUG}", headers=HEADERS
    )
    assert response.status_code == 404


def test_private_detail_404_for_unknown_slug(client: TestClient) -> None:
    response = client.get(
        "/api/v1/practice/private/questions/not-exists-at-all", headers=HEADERS
    )
    assert response.status_code == 404


# ============================================================
# 练习
# ============================================================


def test_private_material_can_start_and_submit_attempt(client: TestClient) -> None:
    started = client.post(
        "/api/v1/practice/attempts",
        headers=HEADERS,
        json={"question_slug": PRIVATE_MATERIAL_SLUG, "answer_text": "Draft answer."},
    )
    assert started.status_code == 200
    attempt_id = started.json()["data"]["id"]
    assert started.json()["data"]["status"] == "draft"

    submitted = client.post(
        f"/api/v1/practice/attempts/{attempt_id}/submit",
        headers=HEADERS,
        json={
            "answer_text": (
                "This is a submitted answer for the private material, long enough "
                "to be checked meaningfully."
            )
        },
    )
    assert submitted.status_code == 200
    assert submitted.json()["data"]["status"] == "submitted"
