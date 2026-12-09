
# ResearchFlow AI - System Architecture

## Project Overview
ResearchFlow AI is a multi-agent research application.

## Technology Stack
- Python
- LangGraph
- Gemini
- FastAPI
- Streamlit
- SQLite
- LangSmith
- DuckDuckGo Search

## Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit UI]
    B --> C[FastAPI]
    C --> D[RBAC Authentication]
    D --> E[LangGraph]

    E --> F[Planner Agent]
    F --> G[Research Agent]
    G --> H[Analyst Agent]
    H --> I[Writer Agent]

    G --> J[DuckDuckGo Search]
    F --> K[Gemini]
    H --> K
    I --> K

    I --> L[Final Report]
    L --> M[SQLite Memory]
    E -.-> N[LangSmith Tracing]
```

## Role Permissions

| Role | Permission |
| Admin | All features and user management |
| Analyst | Research and report access |
| Viewer | Research and personal report access |

## Memory Strategy
SQLite stores research topics, reports and timestamps.
Data remains available after application restart.

## Observability
LangSmith records LangChain/LangGraph execution traces
when valid tracing credentials are configured.
