from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def _login_headers(username: str, password: str) -> dict:
    res = client.post("/login", json={"username": username, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['token']}"}


def test_admin_can_access_admin_route():
    response = client.get(
        "/admin/users",
        headers=_login_headers("admin", "admin123"),
    )
    assert response.status_code == 200


def test_viewer_cannot_access_admin_route():
    response = client.get(
        "/admin/users",
        headers=_login_headers("viewer", "viewer123"),
    )
    assert response.status_code == 403


def test_analyst_cannot_access_admin_route():
    response = client.get(
        "/admin/users",
        headers=_login_headers("analyst", "analyst123"),
    )
    assert response.status_code == 403


def test_unauthenticated_x_role_spoofing_rejected():
    response = client.get(
        "/admin/users",
        headers={"X-Role": "admin"},
    )
    assert response.status_code == 401


def test_missing_token_rejected_on_protected_routes():
    assert client.get("/admin/users").status_code == 401
    assert client.get("/history").status_code == 401
    assert client.post("/research", json={"topic": "AI"}).status_code == 401


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
