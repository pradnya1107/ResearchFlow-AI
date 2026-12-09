
from langgraph.graph import StateGraph, START, END

from agents.state import ResearchState
from agents.nodes import (
    planner,
    researcher,
    source_verifier,
    analyst,
    writer
)


def build_graph():
    workflow = StateGraph(ResearchState)

    # Register agents
    workflow.add_node("planner", planner)
    workflow.add_node("researcher", researcher)
    workflow.add_node("source_verifier", source_verifier)
    workflow.add_node("analyst", analyst)
    workflow.add_node("writer", writer)

    # Define execution order
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "source_verifier")
    workflow.add_edge("source_verifier", "analyst")
    workflow.add_edge("analyst", "writer")
    workflow.add_edge("writer", END)

    return workflow.compile()


research_graph = build_graph()


def run_research(topic: str):
    initial_state = {
        "topic": topic,
        "plan": [],
        "sources": [],
        "findings": "",
        "analysis": "",
        "report": "",
        "steps": []
    }

    return research_graph.invoke(initial_state)
