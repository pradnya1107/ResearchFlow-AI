
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_admin_login():
    response = client.post(
        "/login",
        json={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_analyst_login():
    response = client.post(
        "/login",
        json={"username": "analyst", "password": "analyst123"}
    )
    assert response.status_code == 200
    assert response.json()["role"] == "analyst"


def test_viewer_login():
    response = client.post(
        "/login",
        json={"username": "viewer", "password": "viewer123"}
    )
    assert response.status_code == 200
    assert response.json()["role"] == "viewer"


def test_invalid_login():
    response = client.post(
        "/login",
        json={"username": "admin", "password": "wrong"}
    )
    assert response.status_code == 401


def test_admin_access():
    response = client.get(
        "/admin/users",
        headers={"X-Role": "admin"}
    )
    assert response.status_code == 200


def test_viewer_denied_admin_access():
    response = client.get(
        "/admin/users",
        headers={"X-Role": "viewer"}
    )
    assert response.status_code == 403
