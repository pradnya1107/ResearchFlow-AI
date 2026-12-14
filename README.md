# 1. ResearchFlow AI
### Multi-Agent AI Research Assistant using LangGraph, Gemini, FastAPI & Streamlit

---

## 2. Project Overview

**ResearchFlow AI** is an end-to-end multi-agent research automation platform that orchestrates five specialized agents using **LangGraph**, generates structured research reports with **Google Gemini** and **DuckDuckGo (`ddgs`)**, enforces **Role-Based Access Control (RBAC)** via **FastAPI** with signed Bearer tokens, persists research history in **SQLite**, and provides an interactive **Streamlit** workspace.

---

## 3. Problem Statement

Conducting structured technical research manually across topic decomposition, web searching, filtering broken URLs, synthesizing evidence, and formatting executive reports is time-consuming. Conversely, relying on a single unguided LLM prompt often produces unstructured output, unverified or broken links, and no role-based access control or persistent history.

---

## 4. Objectives

1. Automate topic-to-report research using a deterministic five-agent **LangGraph** workflow.
2. Separate LLM reasoning (`Planner`, `Analyst`, `Writer`) from live web discovery (`Researcher`) and HTTP reachability checking (`Source Verifier`).
3. Protect backend routes with **PBKDF2-HMAC-SHA256** password verification, **HMAC-SHA256** signed Bearer tokens, and strict **RBAC** (`Admin`, `Analyst`, `Viewer`).
4. Persist per-user research reports in **SQLite** and present a dark-navy **Streamlit** dashboard with Markdown downloads.
5. Support automated **Pytest** verification, **GitHub Actions** CI, **LangSmith** tracing configuration, and **Render** two-service deployment.

---

## 5. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Language | Python 3.11 | Core application runtime |
| Agent Orchestration | LangGraph | Stateful sequential 5-node workflow (`StateGraph`) |
| LLM | Google Gemini (`langchain-google-genai`) | Planning, analysis, and report generation |
| Web Search | DuckDuckGo (`ddgs`) | Web source discovery without paid search keys |
| URL Check | Python `requests` | HTTP `200` reachability check |
| Backend API | FastAPI + Uvicorn | REST endpoints, Pydantic validation, CORS, RBAC |
| Security | PBKDF2-HMAC-SHA256 & HMAC-SHA256 | Password hashing & signed Bearer access tokens |
| Frontend UI | Streamlit | Interactive dashboard & report viewer |
| Database | SQLite (`sqlite3`) | Local persistent research history |
| Tracing | LangSmith | LLM and graph execution observability |
| Testing & CI | Pytest + GitHub Actions | Automated compile & unit/API/UI tests |
| Deployment Config | Render (`render.yaml`) | Two-service web deployment Blueprint |

---

## 6. Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Frontend]
    UI -->|HTTP + Authorization: Bearer Token| API[FastAPI Backend]
    API --> AUTH[Signed Token Auth & RBAC]
    AUTH --> LG[LangGraph StateGraph]
    LG --> P[Planner] --> R[Researcher] --> V[Source Verifier] --> A[Analyst] --> W[Writer]
    W --> DB[(SQLite memory/research.db)]
    W --> API
    API --> UI
    UI --> DL[Markdown Report Download]
    LG -.-> LS[LangSmith Tracing]
```

---

## 7. Five-Agent Workflow

Execution order: **`START → Planner → Researcher → Source Verifier → Analyst → Writer → END`**

1. **Planner Agent (`planner`):** Uses Gemini (`ask_ai`) to generate a 5–7 step research plan in `state["plan"]` (or a 6-step deterministic fallback).
2. **Researcher Agent (`researcher`):** Uses `topic` and `plan[0]` focus across 3 `ddgs` queries to collect up to 8 unique `https://` sources, filtering duplicates and `blocked_terms`.
3. **Source Verifier Agent (`source_verifier`):** Checks each URL with `requests.get(..., timeout=8)` and retains `status_code == 200` reachable URLs *(checks HTTP reachability only—not factual accuracy or credibility)*.
4. **Analyst Agent (`analyst`):** Uses Gemini to synthesize findings, risks, comparisons, solutions, and evidence gaps.
5. **Writer Agent (`writer`):** Uses Gemini to produce an 11-section Markdown report in `state["report"]` (or a structured fallback template).

```mermaid
flowchart TD
    S([START]) --> P[1. Planner Agent - Gemini]
    P --> R[2. Researcher Agent - DDGS]
    R --> V[3. Source Verifier Agent - Requests HTTP 200]
    V --> A[4. Analyst Agent - Gemini]
    A --> W[5. Writer Agent - Gemini]
    W --> E([END])
```

---

## 8. Project Folder Structure

```text
ResearchFlow-AI/
├── .github/workflows/ci.yml             # Python 3.11 compileall + pytest CI
├── agents/                              # LangGraph state, 5 nodes, and compiled graph
│   ├── __init__.py
│   ├── state.py
│   ├── nodes.py
│   └── graph.py
├── backend/                             # FastAPI REST API + PBKDF2/HMAC RBAC
│   ├── __init__.py
│   ├── auth.py
│   └── main.py
├── docs/                                # Architecture, audit, demo & viva guides
│   ├── architecture.md
│   ├── agent_workflow.md
│   ├── design_decisions.md
│   ├── P4_EVALUATION_AUDIT.md
│   ├── P4_DEMO_SCRIPT.md
│   ├── P4_VIVA_QUESTIONS.md
│   ├── PROJECT_FILE_GUIDE.md
│   └── PROJECT_FOLDER_STRUCTURE.md
├── frontend/
│   └── app.py                           # Streamlit UI
├── memory/
│   ├── __init__.py
│   └── database.py                      # SQLite research_history persistence
├── tests/                               # 26 automated Pytest tests
│   ├── test_agent_nodes.py
│   ├── test_agent_workflow.py
│   ├── test_api_and_database.py
│   ├── test_auth.py
│   ├── test_frontend_ui.py
│   └── test_rbac.py
├── .gitignore
├── render.yaml
├── requirements.txt
└── README.md
```

*(Local `.env`, `venv/`, and `memory/research.db` are excluded from Git via `.gitignore`.)*

---

## 9. Installation Steps (Windows / Python 3.11)

```bash
git clone https://github.com/pradnya1107/ResearchFlow-AI.git
cd ResearchFlow-AI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

---

## 10. Environment Variables

Create a `.env` file in the project root (never commit it):

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
AUTH_SECRET_KEY=your_random_secret_key
API_URL=http://127.0.0.1:8000

LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key
LANGCHAIN_PROJECT=ResearchFlow-AI
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
```

---

## 11. Local Demo Login Credentials

> **Note:** For local academic demonstration only. Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes in `backend/auth.py`.

| Role | Username | Password | `/research` & `/history` | `/admin/users` |
|---|---|---|---|---|
| **Admin** | `admin` | `admin123` | Allowed (`200`) | Allowed (`200`) |
| **Analyst** | `analyst` | `analyst123` | Allowed (`200`) | Forbidden (`403`) |
| **Viewer** | `viewer` | `viewer123` | Allowed (`200`) | Forbidden (`403`) |

---

## 12. How to Start the Backend

```bash
venv\Scripts\activate
uvicorn backend.main:app --reload
```
- API Root: `http://127.0.0.1:8000`
- Swagger Docs: `http://127.0.0.1:8000/docs`

---

## 13. How to Start the Frontend

Open a second terminal:
```bash
venv\Scripts\activate
streamlit run frontend/app.py
```
- Streamlit UI: `http://localhost:8501`

---

## 14. API Endpoint Documentation

| Endpoint | Method | Auth / Role | Request | Response (`200 OK`) |
|---|---|---|---|---|
| `/` | `GET` | Public | None | `{"app": "ResearchFlow AI", "status": "online"}` |
| `/health` | `GET` | Public | None | `{"status": "healthy"}` |
| `/login` | `POST` | Public | `{"username", "password"}` | `{"username", "role", "token"}` |
| `/research` | `POST` | Bearer (`admin`/`analyst`/`viewer`) | `{"topic"}` | `topic`, `plan`, `steps`, `sources`, `analysis`, `findings`, `report` |
| `/history` | `GET` | Bearer (`admin`/`analyst`/`viewer`) | None | `{"history": [[id, topic, report, created_at], ...]}` |
| `/admin/users` | `GET` | Bearer (`admin` only) | None | `{"message", "users": [{"username", "role"}, ...]}` |

---

## 15. Authentication and RBAC

- `POST /login` verifies credentials against salted **PBKDF2-HMAC-SHA256** hashes and returns an **HMAC-SHA256 signed token** containing `sub`, `role`, and `exp`.
- All protected routes (`/research`, `/history`, `/admin/users`) call `resolve_identity()`, which **strictly requires `Authorization: Bearer <token>`**.
- Missing, malformed, expired, or tampered tokens return **`401 Unauthorized`**.
- `X-Role` and `X-Username` headers are **never trusted**: `X-Role: admin` without a valid Admin Bearer token returns `401`, and a Viewer Bearer token combined with `X-Role: admin` returns `403 Forbidden` on `/admin/users`.

---

## 16. Testing Instructions

```bash
venv\Scripts\activate
python -m compileall -q agents backend frontend memory
python -m pytest -v
```
- Verified local result: **26 passed, 0 failed, 0 skipped** across 6 test files (mocking external Gemini, DDGS, and HTTP requests).

---

## 17. Render Deployment Instructions

`render.yaml` configures two Render Web Services from this single repository:

1. **Backend (`researchflow-backend`):**
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - Health Check: `/health`
   - Env Vars: `GOOGLE_API_KEY`, `GEMINI_MODEL`, `AUTH_SECRET_KEY` (auto-generated), `LANGCHAIN_TRACING_V2`, `LANGCHAIN_API_KEY`, `LANGCHAIN_PROJECT`, `LANGCHAIN_ENDPOINT`
2. **Frontend (`researchflow-frontend`):**
   - Build: `pip install -r requirements.txt`
   - Start: `streamlit run frontend/app.py --server.address 0.0.0.0 --server.port $PORT`
   - Env Var: `API_URL` (set to your deployed backend service URL)
3. **Free-Tier Storage Caveat:** Render free-tier containers use ephemeral disks, so `memory/research.db` resets on restarts/redeploys unless backed by a persistent disk or PostgreSQL.

---

## 18. Known Limitations

- Demo user store is hardcoded to 3 accounts in `backend/auth.py` (no user registration/DB management or token revocation list).
- `viewer` can execute `/research` and view personal `/history` per current application policy (only `/admin/users` is blocked with `403`).
- `source_verifier` checks HTTP `200` reachability only, not factual correctness; `researcher` uses DDGS snippets rather than full HTML scraping.
- `st.status` displays static stage text while `POST /research` runs synchronously.
- No labeled evaluation dataset exists, so numerical research accuracy is not established.
- LangSmith tracing and Render deployment require live external credentials/network to verify online.

---

## 19. Future Improvements

- Persistent user database with registration, password rotation, and token revocation
- Option to restrict `Viewer` to read-only `/history`
- PostgreSQL persistence for cloud deployments
- Live SSE/WebSocket streaming of LangGraph node transitions (`graph.stream()`)
- Full webpage extraction and automated citation/faithfulness evaluation
