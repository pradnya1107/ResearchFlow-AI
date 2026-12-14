
# Design Decisions

## 1. Why LangGraph?

LangGraph is used to organize the research process into a structured,
stateful workflow. Each agent is represented as a node, and the graph
defines the execution order between agents.

## 2. Why Multiple Agents?

The research process is divided into five agents, each with a specific
responsibility:

1. Planner - creates the research plan.
2. Researcher - searches for relevant information.
3. Source Verifier - checks whether source URLs are accessible.
4. Analyst - analyzes the collected information.
5. Writer - generates the final research report.

This modular design makes the workflow easier to understand, maintain
and extend.

## 3. Why Gemini?

Gemini is used for language-based tasks such as research planning,
analysis and report generation.

The configured model is selected through the project configuration.

## 4. Why DDGS?

DDGS is used to search the web and collect potentially relevant
information for the research topic.

It helps the Researcher agent gather external sources.

## 5. Why Python Requests?

Python Requests is used by the Source Verifier to send HTTP requests
and check whether source URLs are accessible.

URL accessibility does not guarantee that the source information
is accurate or trustworthy.

## 6. Why FastAPI?

FastAPI provides the backend REST API endpoints for login, research,
history and administrative operations.

It also supports role-based access checks implemented in the backend.

## 7. Why Streamlit?

Streamlit is used to build the interactive frontend dashboard.
It provides the user interface for login, research submission,
history viewing and administrative features.

## 8. Why RBAC?

Role-Based Access Control separates application permissions by user role:

- Admin: administrative operations.
- Analyst: research operations.
- Viewer: restricted, read-oriented access.

The backend enforces authentication via HMAC-SHA256 signed Bearer tokens (with PBKDF2-HMAC-SHA256 password verification) and checks role permissions before allowing access to protected operations.

This project uses a hardcoded three-account demo user store in `backend/auth.py` and should not be considered full enterprise authentication without a persistent user database and token revocation.

## 9. Why SQLite?

SQLite is used to store research history persistently without requiring
a separate database server.

It is suitable for a lightweight academic demonstration.

## 10. Why LangSmith?

LangSmith supports tracing and debugging of LLM application execution.
It can help inspect execution traces, latency and errors when tracing
is configured and traces are successfully recorded.

## 11. Why Fallback Handling?

Fallback handling can help the application respond when external
services such as the LLM or web search are unavailable.

Fallback behavior should be documented according to what is actually
implemented in the application.

## 12. Design Summary

The project combines:

- LangGraph for agent orchestration.
- Gemini for language-based tasks.
- DDGS for web search.
- Python Requests for URL accessibility checks.
- FastAPI for backend APIs.
- Streamlit for the frontend.
- SQLite for research history.
- RBAC for role-based permissions.
- LangSmith for optional LLM tracing and debugging.

The architecture is modular so that individual components can be
maintained and improved independently.
