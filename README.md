
# ResearchFlow AI

Multi-Agent Research and Analysis Platform.

## Features
- Admin, Analyst and Viewer roles
- LangGraph multi-agent workflow
- Gemini integration
- DuckDuckGo research search
- SQLite persistent research history
- FastAPI RBAC
- LangSmith tracing
- Streamlit dashboard

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Configure `.env` with Gemini and LangSmith keys.

## Run Backend

```bash
uvicorn backend.main:app --reload
```

## Run Frontend

```bash
streamlit run frontend/app.py
```

## Demo Credentials

| User | Password |
|---|---|
| admin | admin123 |
| analyst | analyst123 |
| viewer | viewer123 |

## RBAC Validation

Viewer cannot access `/admin/users`.
Expected response: HTTP 403 Forbidden.

## Memory
Research reports are saved in SQLite.

## Architecture
See docs/architecture.md and docs/agent_workflow.md.
