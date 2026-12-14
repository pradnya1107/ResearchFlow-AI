import requests
from agents import nodes


def test_planner_with_ai_response(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "ask_ai",
        lambda prompt: "1. Define Cloud Computing\n2. Security Risks\n\n3. Mitigations",
    )
    state = {"topic": "Cloud Computing", "steps": []}

    result = nodes.planner(state)

    assert len(result["plan"]) == 3
    assert result["plan"][0] == "1. Define Cloud Computing"
    assert "Planner Agent: research plan created" in result["steps"]


def test_planner_fallback_when_ai_unavailable(monkeypatch):
    monkeypatch.setattr(nodes, "ask_ai", lambda prompt: None)
    state = {"topic": "Edge AI", "steps": []}

    result = nodes.planner(state)

    assert len(result["plan"]) == 6
    assert any("Edge AI" in step for step in result["plan"])


def test_researcher_filters_duplicates_http_and_blocked_terms(monkeypatch):
    captured_queries = []

    class FakeDDGS:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def text(self, query, max_results=8):
            captured_queries.append(query)
            return [
                {
                    "title": "Valid Source",
                    "href": "https://example.com/article",
                    "body": "Legitimate research content.",
                },
                {
                    "title": "Duplicate Source",
                    "href": "https://example.com/article",
                    "body": "Duplicate URL should be skipped.",
                },
                {
                    "title": "Insecure HTTP",
                    "href": "http://example.com/insecure",
                    "body": "Non-HTTPS URL should be skipped.",
                },
                {
                    "title": "Online Betting Promo",
                    "href": "https://spam.example.com/bet",
                    "body": "Best online betting site",
                },
            ]

    monkeypatch.setattr(nodes, "DDGS", FakeDDGS)
    state = {
        "topic": "Zero Trust",
        "plan": ["1. Identity Verification Principles"],
        "steps": [],
    }

    result = nodes.researcher(state)

    assert len(result["sources"]) == 1
    assert "https://example.com/article" in result["sources"][0]
    assert any("Identity Verification Principles" in q for q in captured_queries)


def test_researcher_handles_empty_and_exception(monkeypatch):
    class EmptyDDGS:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def text(self, query, max_results=8):
            return []

    monkeypatch.setattr(nodes, "DDGS", EmptyDDGS)
    empty_result = nodes.researcher({"topic": "AI", "plan": [], "steps": []})
    assert empty_result["sources"] == []

    class BrokenDDGS:
        def __enter__(self):
            raise RuntimeError("Search service down")

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    monkeypatch.setattr(nodes, "DDGS", BrokenDDGS)
    error_result = nodes.researcher({"topic": "AI", "plan": [], "steps": []})
    assert error_result["sources"] == []
    assert "Researcher Agent: source search completed" in error_result["steps"]


def test_source_verifier_checks_status_and_exceptions(monkeypatch):
    class FakeResponse:
        def __init__(self, status_code):
            self.status_code = status_code

    def fake_get(url, **kwargs):
        if "good.example.com" in url:
            return FakeResponse(200)
        if "notfound.example.com" in url:
            return FakeResponse(404)
        raise requests.RequestException("Connection timed out")

    monkeypatch.setattr(nodes.requests, "get", fake_get)

    state = {
        "sources": [
            "Title: Good\nURL: https://good.example.com/paper\nSummary: OK",
            "Title: Missing\nURL: https://notfound.example.com/404\nSummary: Missing",
            "Title: Timeout\nURL: https://timeout.example.com/slow\nSummary: Slow",
        ],
        "steps": [],
    }

    result = nodes.source_verifier(state)

    assert len(result["sources"]) == 1
    assert "https://good.example.com/paper" in result["sources"][0]
    assert "Source Verification Agent: URL accessibility checked" in result["steps"]


def test_analyst_and_writer_with_ai_and_fallback(monkeypatch):
    monkeypatch.setattr(nodes, "ask_ai", lambda prompt: "Structured AI output")

    analyst_out = nodes.analyst(
        {"topic": "RAG", "plan": ["1. Basics"], "sources": [], "steps": []}
    )
    assert analyst_out["analysis"] == "Structured AI output"
    assert analyst_out["findings"] == "Structured AI output"

    writer_out = nodes.writer(
        {
            "topic": "RAG",
            "plan": ["1. Basics"],
            "sources": [],
            "analysis": "Structured AI output",
            "steps": [],
        }
    )
    assert writer_out["report"] == "Structured AI output"

    monkeypatch.setattr(nodes, "ask_ai", lambda prompt: None)
    analyst_fb = nodes.analyst(
        {"topic": "RAG", "plan": [], "sources": [], "steps": []}
    )
    assert "AI analysis could not be generated" in analyst_fb["analysis"]

    writer_fb = nodes.writer(
        {
            "topic": "RAG",
            "plan": ["1. Basics"],
            "sources": [],
            "analysis": analyst_fb["analysis"],
            "steps": [],
        }
    )
    assert "# Research Report: RAG" in writer_fb["report"]
    assert "Gemini report generation was unavailable" in writer_fb["report"]
