"""基础接口测试：健康检查、项目信息、数据库连通性。"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_exact_structure() -> None:
    """health 接口必须严格返回约定的三段式结构。"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {
        "code": 200,
        "message": "success",
        "data": {
            "status": "healthy",
            "project": "YiLian CET",
        },
    }


def test_project_info() -> None:
    response = client.get("/api/v1/")
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == 200
    assert body["data"]["name"] == "YiLian CET"
    assert body["data"]["api_prefix"] == "/api/v1"


def test_database_connection() -> None:
    """数据库应处于可连接状态。"""
    response = client.get("/api/v1/")
    db = response.json()["data"]["database"]
    assert db["connected"] is True
    assert db["error"] is None


def test_404_uses_unified_structure() -> None:
    """未匹配路由也应返回统一响应结构。"""
    response = client.get("/api/v1/not-exist")
    assert response.status_code == 404
    body = response.json()
    assert body["code"] == 404
    assert "data" in body
