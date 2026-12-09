
from agents.graph import run_research
import agents.nodes as nodes


def test_complete_agent_workflow(monkeypatch):

    class FakeDDGS:
        def text(self, topic, max_results=5):
            return [
                {
                    "title": "AI Research",
                    "body": "Artificial intelligence research information.",
                    "href": "https://example.com/ai"
                }
            ]

    monkeypatch.setattr(nodes, "DDGS", FakeDDGS)
    monkeypatch.setattr(nodes, "ask_ai", lambda prompt: None)

    result = run_research("Generative AI")

    assert result["topic"] == "Generative AI"
    assert len(result["plan"]) > 0
    assert len(result["sources"]) > 0
    assert result["analysis"]
    assert result["report"]

    assert len(result["steps"]) == 4
