"""内容管理后台测试。

覆盖：管理员认证与权限隔离、词汇编辑与审核、单条/批量发布、
退回修改与下架、普通用户无法访问管理接口、草稿不可见、
已发布词汇可正常学习、审核日志可追溯。

用独立内存库导入词汇数据 + 手动创建管理员（PBKDF2 哈希），
不读写开发库 backend/yilian_cet.db。
"""

from __future__ import annotations

import base64
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.admin import AdminRole, AdminUser, VocabularyAdminAction, VocabularyReviewAuditLog
from app.models.vocabulary import (
    ContentReviewStatus,
    TranslationVocabulary,
    VocabularyItem,
    VocabularyItemType,
)
from scripts.import_vocabulary import import_items

ADMIN_USERNAME = "test-admin"
ADMIN_PASSWORD = "test-password-123"


def _basic(username: str, password: str) -> dict[str, str]:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {token}"}


@pytest.fixture()
def admin_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False, class_=Session)
    with factory() as db:
        import_items(db)
        db.add(
            AdminUser(
                username=ADMIN_USERNAME,
                password_hash=hash_password(ADMIN_PASSWORD),
                role=AdminRole.SUPER_ADMIN,
                is_active=True,
            )
        )
        db.commit()
    return engine


@pytest.fixture()
def admin_client(admin_engine) -> Generator[TestClient, None, None]:
    factory = sessionmaker(bind=admin_engine, expire_on_commit=False, class_=Session)

    def override_get_db() -> Generator[Session, None, None]:
        db = factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    try:
        yield client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture()
def admin_auth() -> dict[str, str]:
    return _basic(ADMIN_USERNAME, ADMIN_PASSWORD)


def _first_draft_word_id(admin_engine) -> int:
    factory = sessionmaker(bind=admin_engine, expire_on_commit=False, class_=Session)
    with factory() as db:
        item = db.scalar(
            select(VocabularyItem)
            .where(VocabularyItem.item_type == VocabularyItemType.WORD)
            .order_by(VocabularyItem.id)
            .limit(1)
        )
        return item.id


# ============================================================
# 认证与权限隔离
# ============================================================

def test_admin_me_requires_auth(admin_client):
    r = admin_client.get("/api/v1/admin/me")
    assert r.status_code == 401


def test_admin_me_wrong_password(admin_client):
    r = admin_client.get("/api/v1/admin/me", headers=_basic(ADMIN_USERNAME, "wrong"))
    assert r.status_code == 401


def test_admin_me_ok(admin_client, admin_auth):
    r = admin_client.get("/api/v1/admin/me", headers=admin_auth)
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["username"] == ADMIN_USERNAME
    assert data["role"] == "super_admin"


def test_plain_client_id_cannot_access_admin(admin_client):
    # 普通匿名 X-Client-Id 不能访问管理接口
    r = admin_client.get("/api/v1/admin/vocabulary", headers={"X-Client-Id": "anon-123"})
    assert r.status_code == 401


def test_admin_apis_all_require_auth(admin_client):
    for path in [
        "/api/v1/admin/vocabulary",
        "/api/v1/admin/vocabulary/stats",
        "/api/v1/admin/sources",
        "/api/v1/admin/audit-logs",
    ]:
        assert admin_client.get(path).status_code == 401, path


# ============================================================
# 统计 / 列表
# ============================================================

def test_stats_all_draft(admin_client, admin_auth):
    r = admin_client.get("/api/v1/admin/vocabulary/stats", headers=admin_auth)
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["total"] > 0
    assert data["draft"] == data["total"]  # 全部草稿
    assert data["published"] == 0


def test_list_returns_drafts_to_admin(admin_client, admin_auth):
    r = admin_client.get("/api/v1/admin/vocabulary?page_size=5", headers=admin_auth)
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["total"] > 0
    assert len(data["items"]) == 5


def test_list_filter_by_type(admin_client, admin_auth):
    r = admin_client.get(
        "/api/v1/admin/vocabulary?item_type=word&page_size=100", headers=admin_auth
    )
    assert r.status_code == 200
    for item in r.json()["data"]["items"]:
        assert item["item_type"] == "word"


def test_list_filter_published_state(admin_client, admin_auth):
    # 全部未发布 → published 为空，never 为全量
    r_pub = admin_client.get(
        "/api/v1/admin/vocabulary?published_state=published&page_size=1", headers=admin_auth
    )
    assert r_pub.json()["data"]["total"] == 0
    r_never = admin_client.get(
        "/api/v1/admin/vocabulary?published_state=never&page_size=1", headers=admin_auth
    )
    assert r_never.json()["data"]["total"] > 0


# ============================================================
# 编辑
# ============================================================

def test_edit_word_headword_and_sense(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    body = {
        "headword": "heritage-edited",
        "phonetic_br": "/ˈhɛrɪtɪdʒ/",
        "senses": [
            {"part_of_speech": "n", "meaning_cn": "遗产（编辑后）", "usage_note": None}
        ],
    }
    r = admin_client.put(
        f"/api/v1/admin/vocabulary/{item_id}", json=body, headers=admin_auth
    )
    assert r.status_code == 200
    detail = r.json()["data"]
    assert detail["display_text"] == "heritage-edited"
    assert detail["senses"][0]["meaning_cn"] == "遗产（编辑后）"


def test_edit_requires_auth(admin_client, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    r = admin_client.put(f"/api/v1/admin/vocabulary/{item_id}", json={"headword": "x"})
    assert r.status_code == 401


# ============================================================
# 审核动作
# ============================================================

def test_approve_then_publish(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    # 通过审核（暂不发布）
    r = admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/approve", json={}, headers=admin_auth
    )
    assert r.status_code == 200
    assert r.json()["data"]["review_status"] == "approved"
    assert r.json()["data"]["is_published"] is False
    # 发布
    r2 = admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/publish", json={}, headers=admin_auth
    )
    assert r2.status_code == 200
    assert r2.json()["data"]["is_published"] is True


def test_reject_sets_rejected_and_unpublished(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    r = admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/reject",
        json={"note": "释义不准确"},
        headers=admin_auth,
    )
    assert r.status_code == 200
    assert r.json()["data"]["review_status"] == "rejected"
    assert r.json()["data"]["is_published"] is False


def test_unpublish_sets_unpublished(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/publish", json={}, headers=admin_auth
    )
    r = admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/unpublish", json={}, headers=admin_auth
    )
    assert r.status_code == 200
    assert r.json()["data"]["is_published"] is False
    # 已下架分类应能查到
    r2 = admin_client.get(
        "/api/v1/admin/vocabulary?published_state=unpublished&page_size=100",
        headers=admin_auth,
    )
    assert r2.json()["data"]["total"] >= 1


def test_mark_review_sets_pending(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    r = admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/mark-review", json={}, headers=admin_auth
    )
    assert r.status_code == 200
    assert r.json()["data"]["review_status"] == "pending"


# ============================================================
# 批量发布（预览 → 确认）
# ============================================================

def test_batch_preview_then_publish(admin_client, admin_auth, admin_engine):
    preview = admin_client.get(
        "/api/v1/admin/vocabulary-batch/preview?item_type=word", headers=admin_auth
    )
    assert preview.status_code == 200
    ids = preview.json()["data"]["ids"]
    count = preview.json()["data"]["count"]
    assert count == len(ids) > 0

    # 只发布前 5 个
    subset = ids[:5]
    r = admin_client.post(
        "/api/v1/admin/vocabulary-batch/publish",
        json={"ids": subset, "note": "测试批量发布"},
        headers=admin_auth,
    )
    assert r.status_code == 200
    assert r.json()["data"]["published"] == 5


def test_batch_publish_requires_auth(admin_client):
    r = admin_client.post(
        "/api/v1/admin/vocabulary-batch/publish", json={"ids": [1]}
    )
    assert r.status_code == 401


def test_batch_publish_is_idempotent(admin_client, admin_auth):
    preview = admin_client.get(
        "/api/v1/admin/vocabulary-batch/preview?item_type=word", headers=admin_auth
    )
    ids = preview.json()["data"]["ids"][:3]
    admin_client.post(
        "/api/v1/admin/vocabulary-batch/publish", json={"ids": ids}, headers=admin_auth
    )
    # 再次发布同样 id，应跳过已发布，返回 0
    r2 = admin_client.post(
        "/api/v1/admin/vocabulary-batch/publish", json={"ids": ids}, headers=admin_auth
    )
    assert r2.json()["data"]["published"] == 0


# ============================================================
# 审计日志
# ============================================================

def test_audit_logs_recorded(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/publish", json={}, headers=admin_auth
    )
    r = admin_client.get("/api/v1/admin/audit-logs", headers=admin_auth)
    assert r.status_code == 200
    logs = r.json()["data"]["items"]
    assert len(logs) >= 1
    actions = {l["action"] for l in logs}
    assert "publish" in actions
    # 操作人和时间已记录
    for l in logs:
        assert l["admin_username"] == ADMIN_USERNAME
        assert l["created_at"]


def test_audit_log_filter_by_item(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/approve", json={}, headers=admin_auth
    )
    r = admin_client.get(
        f"/api/v1/admin/audit-logs?item_id={item_id}", headers=admin_auth
    )
    assert r.status_code == 200
    for l in r.json()["data"]["items"]:
        assert l["item_id"] == item_id


# ============================================================
# 普通用户学习联动（发布后可见，草稿不可见）
# ============================================================

def test_published_word_visible_to_public(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    # 发布前：公开列表不可见
    before = admin_client.get("/api/v1/vocabulary?page_size=50")
    assert all(i["id"] != item_id for i in before.json()["data"]["items"])

    # 发布
    admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/publish", json={}, headers=admin_auth
    )
    after = admin_client.get("/api/v1/vocabulary?page_size=50")
    ids = [i["id"] for i in after.json()["data"]["items"]]
    assert item_id in ids


def test_unpublished_word_invisible_after_unpublish(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/publish", json={}, headers=admin_auth
    )
    admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/unpublish", json={}, headers=admin_auth
    )
    after = admin_client.get("/api/v1/vocabulary?page_size=50")
    ids = [i["id"] for i in after.json()["data"]["items"]]
    assert item_id not in ids


def test_rejected_word_invisible_to_public(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/reject", json={}, headers=admin_auth
    )
    after = admin_client.get("/api/v1/vocabulary?page_size=50")
    ids = [i["id"] for i in after.json()["data"]["items"]]
    assert item_id not in ids


def test_published_word_detail_accessible(admin_client, admin_auth, admin_engine):
    item_id = _first_draft_word_id(admin_engine)
    admin_client.post(
        f"/api/v1/admin/vocabulary/{item_id}/publish", json={}, headers=admin_auth
    )
    r = admin_client.get(f"/api/v1/vocabulary/{item_id}")
    assert r.status_code == 200
    assert r.json()["data"]["id"] == item_id
