
from agents import nodes
from agents.graph import run_research


def test_complete_agent_workflow(monkeypatch):

    # Mock DuckDuckGo search
    class FakeDDGS:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def text(self, topic, max_results=5):
            return [
                {
                    "title": "AI Research",
                    "body": "Artificial intelligence research information.",
                    "href": "https://example.com/ai"
                }
            ]

    # Mock HTTP response for source verification
    class FakeResponse:
        status_code = 200

    # Mock external services and AI responses
    monkeypatch.setattr(nodes, "DDGS", FakeDDGS)
    monkeypatch.setattr(nodes, "ask_ai", lambda prompt: None)
    monkeypatch.setattr(
        nodes.requests,
        "get",
        lambda *args, **kwargs: FakeResponse()
    )

    # Execute complete LangGraph workflow
    result = run_research("Generative AI")

    # Validate workflow output
    assert result["topic"] == "Generative AI"
    assert len(result["plan"]) > 0
    assert len(result["sources"]) > 0
    assert result["analysis"] is not None
    assert result["report"] is not None
    assert len(result["steps"]) > 0
