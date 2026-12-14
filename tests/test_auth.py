from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def _login_token(username: str, password: str) -> str:
    res = client.post("/login", json={"username": username, "password": password})
    assert res.status_code == 200
    return res.json()["token"]


def test_admin_login():
    response = client.post(
        "/login",
        json={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "admin"
    assert body["username"] == "admin"
    assert "." in body["token"]


def test_analyst_login():
    response = client.post(
        "/login",
        json={"username": "analyst", "password": "analyst123"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "analyst"
    assert "." in body["token"]


def test_viewer_login():
    response = client.post(
        "/login",
        json={"username": "viewer", "password": "viewer123"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "viewer"
    assert "." in body["token"]


def test_invalid_login():
    response = client.post(
        "/login",
        json={"username": "admin", "password": "wrong"}
    )
    assert response.status_code == 401


def test_admin_access():
    token = _login_token("admin", "admin123")
    response = client.get(
        "/admin/users",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200


def test_viewer_denied_admin_access():
    token = _login_token("viewer", "viewer123")
    response = client.get(
        "/admin/users",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403
