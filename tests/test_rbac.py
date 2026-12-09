
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_admin_can_access_admin_route():
    response = client.get(
        "/admin/users",
        headers={"X-Role": "admin"}
    )

    assert response.status_code == 200


def test_viewer_cannot_access_admin_route():
    response = client.get(
        "/admin/users",
        headers={"X-Role": "viewer"}
    )

    assert response.status_code == 403


def test_analyst_cannot_access_admin_route():
    response = client.get(
        "/admin/users",
        headers={"X-Role": "analyst"}
    )

    assert response.status_code == 403


def test_invalid_role_cannot_access_admin_route():
    response = client.get(
        "/admin/users",
        headers={"X-Role": "guest"}
    )

    assert response.status_code == 403


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
