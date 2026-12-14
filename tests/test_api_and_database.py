import pytest
from fastapi.testclient import TestClient

from backend import auth, main
from memory import database

client = TestClient(main.app)


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    test_db = tmp_path / "test_research.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)
    database.initialize_db()
    return test_db


def _get_token(username: str, password: str) -> str:
    res = client.post("/login", json={"username": username, "password": password})
    assert res.status_code == 200
    return res.json()["token"]


def test_database_save_and_user_isolation(isolated_db):
    database.save_research("analyst", "Topic A", "Report A")
    database.save_research("viewer", "Topic B", "Report B")
    database.save_research("analyst", "Topic C", "Report C")

    analyst_rows = database.get_history("analyst")
    viewer_rows = database.get_history("viewer")

    assert len(analyst_rows) == 2
    assert analyst_rows[0][1] == "Topic C"
    assert analyst_rows[1][1] == "Topic A"
    assert len(viewer_rows) == 1
    assert viewer_rows[0][1] == "Topic B"


def test_root_and_health_endpoints():
    root_res = client.get("/")
    health_res = client.get("/health")

    assert root_res.status_code == 200
    assert root_res.json()["status"] == "online"
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "healthy"


def test_token_verification_expiration_and_anti_spoofing():
    admin_token = _get_token("admin", "admin123")
    viewer_token = _get_token("viewer", "viewer123")

    claims = auth.verify_access_token(admin_token)
    assert claims == {"username": "admin", "role": "admin"}

    ok_res = client.get(
        "/admin/users",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert ok_res.status_code == 200
    assert len(ok_res.json()["users"]) == 3

    # Viewer token combined with spoofed X-Role: admin must still return 403
    spoof_res = client.get(
        "/admin/users",
        headers={
            "Authorization": f"Bearer {viewer_token}",
            "X-Role": "admin",
        },
    )
    assert spoof_res.status_code == 403

    # X-Role: admin without Bearer token must return 401
    no_token_spoof = client.get(
        "/admin/users",
        headers={"X-Role": "admin"},
    )
    assert no_token_spoof.status_code == 401

    # Tampered signature -> 401
    tampered_res = client.get(
        "/admin/users",
        headers={"Authorization": f"Bearer {viewer_token}tampered"},
    )
    assert tampered_res.status_code == 401

    # Malformed token & wrong auth scheme -> 401
    assert (
        client.get("/admin/users", headers={"Authorization": "Bearer not-a-token"}).status_code
        == 401
    )
    assert (
        client.get("/admin/users", headers={"Authorization": "Basic abc123"}).status_code
        == 401
    )

    # Expired token -> 401
    expired_token = auth.create_access_token("admin", "admin", ttl_seconds=-10)
    expired_res = client.get(
        "/admin/users",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert expired_res.status_code == 401

    # Forged role/unknown user claims -> 401 even if signed with secret
    bad_claims_token = auth.create_access_token("ghost", "admin")
    assert (
        client.get(
            "/admin/users",
            headers={"Authorization": f"Bearer {bad_claims_token}"},
        ).status_code
        == 401
    )


def test_research_and_history_endpoints_with_user_isolation(isolated_db, monkeypatch):
    def fake_run_research(topic: str):
        return {
            "topic": topic,
            "plan": ["1. Overview"],
            "sources": ["Title: Example\nURL: https://example.com\nSummary: Data"],
            "findings": "Key insight",
            "analysis": "Key insight",
            "report": f"# Report on {topic}",
            "steps": ["Planner Agent: research plan created"],
        }

    monkeypatch.setattr(main, "run_research", fake_run_research)

    viewer_token = _get_token("viewer", "viewer123")
    analyst_token = _get_token("analyst", "analyst123")

    res = client.post(
        "/research",
        json={"topic": "LangGraph RBAC"},
        headers={"Authorization": f"Bearer {viewer_token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["topic"] == "LangGraph RBAC"
    assert body["report"] == "# Report on LangGraph RBAC"

    viewer_hist = client.get(
        "/history",
        headers={"Authorization": f"Bearer {viewer_token}"},
    )
    analyst_hist = client.get(
        "/history",
        headers={"Authorization": f"Bearer {analyst_token}"},
    )
    assert viewer_hist.status_code == 200
    assert len(viewer_hist.json()["history"]) == 1
    assert viewer_hist.json()["history"][0][1] == "LangGraph RBAC"
    assert analyst_hist.status_code == 200
    assert analyst_hist.json()["history"] == []


def test_research_and_history_validation_and_error_handling(isolated_db, monkeypatch):
    analyst_token = _get_token("analyst", "analyst123")
    admin_token = _get_token("admin", "admin123")

    empty_res = client.post(
        "/research",
        json={"topic": "   "},
        headers={"Authorization": f"Bearer {analyst_token}"},
    )
    assert empty_res.status_code == 400

    unauth_research = client.post(
        "/research",
        json={"topic": "AI"},
        headers={"X-Role": "admin"},
    )
    assert unauth_research.status_code == 401

    unauth_history = client.get(
        "/history",
        headers={"X-Role": "viewer"},
    )
    assert unauth_history.status_code == 401

    def broken_run(topic: str):
        raise RuntimeError("Simulated graph crash")

    monkeypatch.setattr(main, "run_research", broken_run)
    crash_res = client.post(
        "/research",
        json={"topic": "AI"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert crash_res.status_code == 500
