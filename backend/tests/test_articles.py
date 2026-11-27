"""学习中心接口测试：列表、筛选、分页、详情、排序、错误处理。"""

from __future__ import annotations

from fastapi.testclient import TestClient

SEED_ARTICLE_COUNT = 3
FESTIVAL_SLUG = "chinese-traditional-festivals"
DRAFT_SLUG = "draft-sample"


def _data(response) -> dict:
    body = response.json()
    assert body["code"] == 200, body
    return body["data"]


def test_list_returns_only_published_articles(client: TestClient) -> None:
    data = _data(client.get("/api/v1/articles"))
    assert data["total"] == SEED_ARTICLE_COUNT
    slugs = [item["slug"] for item in data["items"]]
    assert DRAFT_SLUG not in slugs
    # 列表项必须带中文展示名，前端无需自行映射
    first = data["items"][0]
    assert first["category_label"]
    assert first["level_label"]
    assert first["source_type_label"] == "平台原创练习素材"


def test_keyword_search_matches_title(client: TestClient) -> None:
    data = _data(client.get("/api/v1/articles", params={"keyword": "高铁"}))
    assert data["total"] == 1
    assert data["items"][0]["slug"] == "china-high-speed-rail"


def test_keyword_search_matches_summary(client: TestClient) -> None:
    # 「土地」只出现在《城市里的绿色空间》的简介里，标题中并没有
    data = _data(client.get("/api/v1/articles", params={"keyword": "土地"}))
    assert data["total"] == 1
    assert data["items"][0]["slug"] == "urban-green-space"


def test_keyword_search_no_result(client: TestClient) -> None:
    data = _data(client.get("/api/v1/articles", params={"keyword": "不存在的关键词"}))
    assert data["total"] == 0
    assert data["items"] == []


def test_category_filter(client: TestClient) -> None:
    data = _data(
        client.get("/api/v1/articles", params={"category": "technology_innovation"})
    )
    assert data["total"] == 1
    assert data["items"][0]["category"] == "technology_innovation"


def test_category_filter_empty_state(client: TestClient) -> None:
    """没有文章的分类应如实返回空，而不是伪造数据。"""
    data = _data(client.get("/api/v1/articles", params={"category": "chinese_history"}))
    assert data["total"] == 0
    assert data["items"] == []


def test_level_filter(client: TestClient) -> None:
    data = _data(client.get("/api/v1/articles", params={"level": "cet6_advanced"}))
    assert data["total"] == 1
    assert data["items"][0]["level"] == "cet6_advanced"


def test_combined_filter(client: TestClient) -> None:
    params = {"category": "traditional_culture", "level": "cet6_advanced"}
    data = _data(client.get("/api/v1/articles", params=params))
    assert data["total"] == 0


def test_pagination(client: TestClient) -> None:
    first = _data(client.get("/api/v1/articles", params={"page": 1, "page_size": 2}))
    assert first["total"] == SEED_ARTICLE_COUNT
    assert first["page"] == 1
    assert first["page_size"] == 2
    assert first["pages"] == 2
    assert len(first["items"]) == 2

    second = _data(client.get("/api/v1/articles", params={"page": 2, "page_size": 2}))
    assert len(second["items"]) == 1
    # 两页之间不应出现重复记录
    assert {item["id"] for item in first["items"]} & {
        item["id"] for item in second["items"]
    } == set()


def test_pagination_out_of_range_returns_empty(client: TestClient) -> None:
    data = _data(client.get("/api/v1/articles", params={"page": 99, "page_size": 2}))
    assert data["items"] == []
    assert data["total"] == SEED_ARTICLE_COUNT


def test_detail_returns_bilingual_sentences(client: TestClient) -> None:
    data = _data(client.get(f"/api/v1/articles/{FESTIVAL_SLUG}"))

    assert data["slug"] == FESTIVAL_SLUG
    assert data["source_type"] == "original"
    assert "非历年真题" in data["source_label"]
    assert data["exam_type"] is None and data["exam_year"] is None

    assert data["stats"]["paragraph_count"] >= 3
    assert data["stats"]["sentence_count"] >= 6
    assert data["stats"]["annotations"]["total"] >= 10
    assert data["stats"]["annotations"]["vocabulary"] > 0
    assert data["stats"]["annotations"]["phrase"] > 0
    assert data["stats"]["annotations"]["sentence_pattern"] > 0

    for sentence in data["sentences"]:
        assert sentence["chinese_text"].strip()
        assert sentence["english_text"].strip()


def test_detail_annotation_offsets_match_text(client: TestClient) -> None:
    """端到端校验：接口返回的位置切出来的文本必须等于标注文本。"""
    data = _data(client.get(f"/api/v1/articles/{FESTIVAL_SLUG}"))
    checked = 0
    for sentence in data["sentences"]:
        english = sentence["english_text"]
        chinese = sentence["chinese_text"]
        for annotation in sentence["annotations"]:
            assert english[annotation["english_start"] : annotation["english_end"]] == (
                annotation["english_text"]
            )
            assert chinese[annotation["chinese_start"] : annotation["chinese_end"]] == (
                annotation["chinese_text"]
            )
            checked += 1
    assert checked >= 10


def test_detail_sentences_sorted_by_paragraph_and_order(client: TestClient) -> None:
    data = _data(client.get(f"/api/v1/articles/{FESTIVAL_SLUG}"))
    orders = [item["sort_order"] for item in data["sentences"]]
    assert orders == sorted(orders)

    paragraphs = [item["paragraph_index"] for item in data["sentences"]]
    assert paragraphs == sorted(paragraphs)

    # 每个段落内的句子序号应从 0 连续递增
    for paragraph in set(paragraphs):
        indexes = [
            item["sentence_index"]
            for item in data["sentences"]
            if item["paragraph_index"] == paragraph
        ]
        assert indexes == list(range(len(indexes)))


def test_detail_annotations_sorted_by_sort_order(client: TestClient) -> None:
    data = _data(client.get(f"/api/v1/articles/{FESTIVAL_SLUG}"))
    for sentence in data["sentences"]:
        orders = [item["sort_order"] for item in sentence["annotations"]]
        assert orders == sorted(orders)


def test_detail_annotation_types_covered(client: TestClient) -> None:
    data = _data(client.get(f"/api/v1/articles/{FESTIVAL_SLUG}"))
    types = {
        annotation["annotation_type"]
        for sentence in data["sentences"]
        for annotation in sentence["annotations"]
    }
    assert {"vocabulary", "phrase", "sentence_pattern"} <= types


def test_detail_not_found(client: TestClient) -> None:
    response = client.get("/api/v1/articles/not-exist-slug")
    assert response.status_code == 404
    body = response.json()
    assert body["code"] == 404
    assert body["data"] is None


def test_draft_article_not_accessible(client: TestClient) -> None:
    response = client.get(f"/api/v1/articles/{DRAFT_SLUG}")
    assert response.status_code == 404
    assert "草稿示例" not in response.text


def test_taxonomy_returns_all_options(client: TestClient) -> None:
    data = _data(client.get("/api/v1/articles/taxonomy"))
    assert len(data["categories"]) == 6
    assert len(data["levels"]) == 3
    assert {"code": "traditional_culture", "label": "中国传统文化"} in data["categories"]


def test_invalid_category_returns_422(client: TestClient) -> None:
    response = client.get("/api/v1/articles", params={"category": "not-a-category"})
    assert response.status_code == 422
    assert response.json()["code"] == 422


def test_page_size_out_of_range_returns_422(client: TestClient) -> None:
    assert client.get("/api/v1/articles", params={"page_size": 999}).status_code == 422
    assert client.get("/api/v1/articles", params={"page": 0}).status_code == 422
    assert client.get("/api/v1/articles", params={"page_size": 0}).status_code == 422
