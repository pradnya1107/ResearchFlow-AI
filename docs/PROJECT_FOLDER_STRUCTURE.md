# ResearchFlow AI — Project Folder Structure

## Final Tracked Repository Tree

```text
ResearchFlow-AI/
├── .github/
│   └── workflows/
│       └── ci.yml                       # GitHub Actions CI (compileall + pytest on Python 3.11)
│
├── agents/                              # LangGraph Multi-Agent Orchestration Layer
│   ├── __init__.py                      # Package marker
│   ├── state.py                         # ResearchState TypedDict schema
│   ├── nodes.py                         # Gemini LLM config, DDGS/Requests tools & 5 agent nodes
│   └── graph.py                         # StateGraph definition, compilation & run_research()
│
├── backend/                             # FastAPI REST API & Security Layer
│   ├── __init__.py                      # Package marker
│   ├── auth.py                          # PBKDF2 password hashing, HMAC-SHA256 tokens & RBAC
│   └── main.py                          # FastAPI routes, CORS, request validation & error handling
│
├── docs/                                # Architecture, Audit & Evaluation Documentation
│   ├── architecture.md                  # System architecture & Mermaid diagrams
│   ├── agent_workflow.md                # Detailed 5-agent workflow & state flow
│   ├── design_decisions.md              # Engineering rationale for tools & design choices
│   ├── P4_EVALUATION_AUDIT.md           # Complete P4 compliance & security audit
│   ├── P4_DEMO_SCRIPT.md                # 18-step live mentor demonstration script
│   ├── P4_VIVA_QUESTIONS.md             # 80 technical viva Q&As
│   ├── PROJECT_FILE_GUIDE.md            # Detailed file-by-file mentor explanation guide
│   └── PROJECT_FOLDER_STRUCTURE.md      # Repository folder hierarchy guide
│
├── frontend/                            # User Interface Layer
│   └── app.py                           # Streamlit multi-page dark-navy workspace
│
├── memory/                              # Persistence Layer
│   ├── __init__.py                      # Package marker
│   └── database.py                      # SQLite schema & parameterized CRUD helpers
│
├── tests/                               # Automated Pytest Suite (26 tests)
│   ├── test_agent_nodes.py              # Unit tests for all 5 agent nodes & fallbacks
│   ├── test_agent_workflow.py           # Full mocked LangGraph workflow integration test
│   ├── test_api_and_database.py         # Token security, API routes & isolated SQLite DB tests
│   ├── test_auth.py                     # Login & role token verification tests
│   ├── test_frontend_ui.py              # Streamlit AppTest UI & navigation tests
│   └── test_rbac.py                     # RBAC 200/401/403 & spoofing protection tests
│
├── .gitignore                           # Excludes .env, venv/, *.db, and Python caches
├── README.md                            # Project home page & setup/deployment manual
├── render.yaml                          # Render 2-service deployment Blueprint
└── requirements.txt                     # Python 3.11 dependencies
```

*(Runtime-only local files ignored by Git: `.env`, `venv/`, `memory/research.db`, `__pycache__/`, `.pytest_cache/`.)*

---

## Purpose of Each Folder

| Folder | Responsibility |
|---|---|
| `agents/` | Contains all AI reasoning, web search (`ddgs`), URL checking (`requests`), `ResearchState`, and the LangGraph `StateGraph` pipeline. Kept independent from FastAPI so it can be unit-tested directly. |
| `backend/` | Exposes HTTP REST endpoints via FastAPI, handles login authentication, verifies HMAC-SHA256 Bearer tokens, enforces RBAC (`401`/`403`), and coordinates `agents/` + `memory/`. |
| `frontend/` | Hosts the Streamlit web interface with role-aware navigation, live backend `/health` indicator, Research Studio, History viewer, Admin console, and Markdown downloads. |
| `memory/` | Manages SQLite persistence (`research_history` table in `memory/research.db`) so generated reports survive backend restarts. |
| `docs/` | Houses system architecture diagrams, workflow specs, design rationale, file-by-file guides, live demo script, and 80 viva Q&As. |
| `tests/` | Holds 26 automated Pytest tests covering agents, API endpoints, strict Bearer RBAC, SQLite isolation, and Streamlit UI flows. |
| `.github/workflows/` | Automates syntax checks (`compileall`) and `pytest` execution on GitHub for every push and Pull Request. |
