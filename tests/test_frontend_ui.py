import sys
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "frontend" / "app.py")


class FakeHTTPResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload
        self.text = str(payload)

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


def test_streamlit_login_and_role_navigation():
    captured_auth_headers = []

    def fake_get(url, **kwargs):
        headers = kwargs.get("headers") or {}
        if "Authorization" in headers:
            captured_auth_headers.append(headers["Authorization"])
        if url.endswith("/health"):
            return FakeHTTPResponse(200, {"status": "healthy"})
        if url.endswith("/history"):
            return FakeHTTPResponse(
                200, {"history": [[1, "Cloud Security", "# Report", "2026-12-14T10:00:00"]]}
            )
        if url.endswith("/admin/users"):
            return FakeHTTPResponse(
                200,
                {
                    "message": "Admin access granted",
                    "users": [
                        {"username": "admin", "role": "admin"},
                        {"username": "analyst", "role": "analyst"},
                        {"username": "viewer", "role": "viewer"},
                    ],
                },
            )
        return FakeHTTPResponse(404, {"detail": "Not found"})

    def fake_post(url, **kwargs):
        if url.endswith("/login"):
            return FakeHTTPResponse(
                200, {"username": "admin", "role": "admin", "token": "signed-demo-token"}
            )
        if url.endswith("/research"):
            return FakeHTTPResponse(
                200,
                {
                    "topic": "AI Governance",
                    "plan": ["1. Frameworks"],
                    "steps": ["Planner Agent: research plan created"],
                    "sources": ["Title: NIST\nURL: https://example.com\nSummary: Framework"],
                    "analysis": "Key findings",
                    "findings": "Key findings",
                    "report": "# AI Governance Report",
                },
            )
        return FakeHTTPResponse(404, {"detail": "Not found"})

    with patch("requests.get", side_effect=fake_get), patch("requests.post", side_effect=fake_post):
        at = AppTest.from_file(APP_PATH, default_timeout=10).run()
        assert not at.exception
        assert [b.label for b in at.button] == ["Sign In  →"]

        at.text_input[0].set_value("admin")
        at.text_input[1].set_value("admin123")
        at.button[0].click().run()

        assert not at.exception
        assert at.session_state["logged_in"] is True
        assert at.session_state["role"] == "admin"

        nav_labels = [b.label for b in at.button]
        assert any("Admin" in lbl for lbl in nav_labels)
        assert "Open Research Studio  →" in nav_labels
        assert "View Research History  →" in nav_labels

        # Navigate to Research Studio and submit topic
        at.button(key="open_research").click().run()
        assert at.session_state["page"] == "Research Studio"
        at.text_area[0].set_value("AI Governance")
        at.button[5].click().run()
        assert not at.exception
        assert at.session_state["last_topic"] == "AI Governance"

        # Navigate to History
        at.button(key="nav_History").click().run()
        assert at.session_state["page"] == "History"
        assert not at.exception

        # Navigate to Admin
        at.button(key="nav_Admin").click().run()
        assert at.session_state["page"] == "Admin"
        assert not at.exception
        assert any(h == "Bearer signed-demo-token" for h in captured_auth_headers)

        # Logout
        at.button(key="nav_logout").click().run()
        assert at.session_state["logged_in"] is False


def test_streamlit_viewer_hides_admin_navigation():
    captured_auth_headers = []

    def fake_get(url, **kwargs):
        headers = kwargs.get("headers") or {}
        if "Authorization" in headers:
            captured_auth_headers.append(headers["Authorization"])
        if url.endswith("/health"):
            return FakeHTTPResponse(200, {"status": "healthy"})
        if url.endswith("/history"):
            return FakeHTTPResponse(200, {"history": []})
        return FakeHTTPResponse(404, {})

    def fake_post(url, **kwargs):
        return FakeHTTPResponse(
            200, {"username": "viewer", "role": "viewer", "token": "viewer-token"}
        )

    with patch("requests.get", side_effect=fake_get), patch("requests.post", side_effect=fake_post):
        at = AppTest.from_file(APP_PATH, default_timeout=10).run()
        at.text_input[0].set_value("viewer")
        at.text_input[1].set_value("viewer123")
        at.button[0].click().run()

        assert not at.exception
        assert at.session_state["role"] == "viewer"
        nav_labels = [b.label for b in at.button]
        assert not any("Admin" in lbl for lbl in nav_labels)
