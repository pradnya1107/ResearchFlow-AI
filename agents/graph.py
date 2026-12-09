
from langgraph.graph import StateGraph, START, END
from agents.state import ResearchState
from agents.nodes import planner, researcher, analyst, writer


def build_graph():
    workflow = StateGraph(ResearchState)

    workflow.add_node("planner", planner)
    workflow.add_node("researcher", researcher)
    workflow.add_node("analyst", analyst)
    workflow.add_node("writer", writer)

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "analyst")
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
