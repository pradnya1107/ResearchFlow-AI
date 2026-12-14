# ResearchFlow AI — Complete File-by-File Guide

This guide explains every important file in **ResearchFlow AI** in clear, beginner-friendly English so you can confidently explain any file during your P4 mentor evaluation.

---

## 1. Root Configuration & Project Files

### `README.md`
1. **Exact file path:** `README.md`
2. **Used for:** Main GitHub documentation and setup manual.
3. **Contains:** Overview, problem statement, objectives, tech stack, Mermaid architecture & workflow diagrams, folder structure, setup steps, env vars, demo logins, API endpoints, RBAC security design, testing, Render deployment, limitations, and future improvements.
4. **Important functions/classes:** None (Markdown documentation).
5. **How it works:** GitHub renders it automatically as the repository landing page.
6. **Connects to:** References `agents/`, `backend/`, `frontend/`, `memory/`, `docs/`, `tests/`, `render.yaml`, and `.github/workflows/ci.yml`.
7. **Why required:** Required for GitHub submission and onboarding evaluators.
8. **Mentor explanation:** *"README.md is the front door of our repository—it documents the problem, 5-agent LangGraph architecture, RBAC security model, local setup, testing, and Render deployment."*

### `requirements.txt`
1. **Exact file path:** `requirements.txt`
2. **Used for:** Declaring Python packages needed to run and test ResearchFlow AI.
3. **Contains:** `langgraph`, `langchain`, `langchain-core`, `langchain-google-genai`, `python-dotenv`, `ddgs`, `fastapi`, `uvicorn`, `streamlit`, `requests`, `pytest`.
4. **Important functions/classes:** None (pip dependency manifest).
5. **How it works:** `pip install -r requirements.txt` installs all libraries locally, in GitHub Actions CI, and on Render.
6. **Connects to:** `.github/workflows/ci.yml` and `render.yaml`.
7. **Why required:** Without it, CI and Render cannot install dependencies.
8. **Mentor explanation:** *"requirements.txt locks down the Python libraries needed by the agents, FastAPI, Streamlit, and Pytest so any machine or cloud server installs the exact stack."*

### `render.yaml`
1. **Exact file path:** `render.yaml`
2. **Used for:** Render Blueprint defining two cloud web services from one GitHub repo.
3. **Contains:** `researchflow-backend` (`uvicorn backend.main:app --host 0.0.0.0 --port $PORT`, `/health` probe) and `researchflow-frontend` (`streamlit run frontend/app.py --server.address 0.0.0.0 --server.port $PORT`), plus env var definitions (`sync: false` for secrets, `generateValue: true` for `AUTH_SECRET_KEY`).
4. **Important functions/classes:** None (YAML infrastructure spec).
5. **How it works:** Render reads `render.yaml` to provision both services from `ResearchFlow-AI`.
6. **Connects to:** `requirements.txt`, `backend/main.py`, `frontend/app.py`.
7. **Why required:** Enables reproducible two-service deployment on Render without duplicating the repository.
8. **Mentor explanation:** *"render.yaml lets us deploy both FastAPI and Streamlit as separate Render services from one repo, linked by `API_URL` and using Render's `$PORT`."*

### `.gitignore`
1. **Exact file path:** `.gitignore`
2. **Used for:** Excluding local, sensitive, and generated files from Git commits.
3. **Contains:** Rules ignoring `venv/`, `.venv/`, `.env`, `.env.*`, `__pycache__/`, `*.py[cod]`, `*.db`, `.pytest_cache/`, `.vscode/`, `.DS_Store`, `Thumbs.db`.
4. **Important functions/classes:** None.
5. **How it works:** Git skips matching paths during staging/status checks.
6. **Connects to:** Protects `.env` secrets and `memory/research.db`.
7. **Why required:** Prevents leaking `GOOGLE_API_KEY` / `LANGCHAIN_API_KEY` or committing binary `.db`/`.pyc` files.
8. **Mentor explanation:** *".gitignore keeps our `.env` API keys, virtual environment, Python caches, and local SQLite database out of GitHub."*

---

## 2. Multi-Agent Package (`agents/`)

### `agents/__init__.py`
1. **Exact file path:** `agents/__init__.py`
2. **Used for:** Marking `agents/` as a regular Python package (empty 0-byte file).
3. **Contains:** Empty marker file.
4. **Important functions/classes:** None.
5. **How it works:** Enables clean imports like `from agents.graph import run_research`.
6. **Connects to:** Imported implicitly by `backend/main.py` and `tests/`.
7. **Why required:** Standard Python package structure for reliable test discovery and module imports.
8. **Mentor explanation:** *"It is a standard Python package marker file so `agents` can be imported cleanly by FastAPI and Pytest."*

### `agents/state.py`
1. **Exact file path:** `agents/state.py`
2. **Used for:** Defining the shared state schema passed between all five LangGraph nodes.
3. **Contains:** `ResearchState(TypedDict)` with fields `topic`, `plan`, `sources`, `findings`, `analysis`, `report`, `steps`.
4. **Important functions/classes:** `ResearchState`.
5. **How it works:** `StateGraph(ResearchState)` validates and tracks which fields each node reads and updates.
6. **Connects to:** Imported by `agents/graph.py`; matches keys returned in `agents/nodes.py`.
7. **Why required:** Core data contract of the LangGraph workflow.
8. **Mentor explanation:** *"ResearchState is like a shared notebook passed from Agent 1 to Agent 5—each agent reads previous fields and adds its own output."*

### `agents/nodes.py`
1. **Exact file path:** `agents/nodes.py`
2. **Used for:** Implementing Gemini LLM configuration, helper invocation, web search, URL checking, and all 5 agent node functions.
3. **Contains:** Env loading (`load_dotenv(override=True)`), Gemini setup, prompt templates, DDGS search logic, Requests HTTP checks, and deterministic fallbacks.
4. **Important functions/classes:**
   - `get_llm()` — Configures `ChatGoogleGenerativeAI` (`GEMINI_MODEL`, `temperature=0.2`, `timeout=60`, `max_retries=1`).
   - `ask_ai(prompt)` — Calls `llm.invoke(prompt)`, extracts string/block text, returns `None` on failure.
   - `planner(state)` — Creates 5–7 research steps via Gemini (6-step fallback if unavailable).
   - `researcher(state)` — Runs 3 `DDGS().text()` queries using `topic` and `plan[0]` focus; filters `https://`, deduplicates URLs, filters `blocked_terms`, caps at 8 sources.
   - `source_verifier(state)` — Extracts URLs via regex and checks `requests.get(..., timeout=8)` for `status_code == 200` (reachability only, not factual verification).
   - `analyst(state)` — Analyzes `plan` and `sources` via Gemini into `analysis` and `findings`.
   - `writer(state)` — Generates an 11-section Markdown `report` via Gemini (template fallback if unavailable).
5. **How it works:** Each node takes `state`, performs its specialized step, and returns a dict of updated state fields plus an entry in `steps`.
6. **Connects to:** Imported by `agents/graph.py` and `tests/test_agent_nodes.py`, `tests/test_agent_workflow.py`.
7. **Why required:** Contains all agent intelligence, tool calls, and error fallbacks.
8. **Mentor explanation:** *"nodes.py holds our 5 specialist agents—three powered by Gemini (`planner`, `analyst`, `writer`) and two powered by Python web tools (`researcher` using DDGS and `source_verifier` using Requests)."*

### `agents/graph.py`
1. **Exact file path:** `agents/graph.py`
2. **Used for:** Connecting the 5 agent nodes into an executable LangGraph `StateGraph`.
3. **Contains:** Graph builder, compiled `research_graph` instance, and `run_research(topic)` entry point.
4. **Important functions/classes:**
   - `build_graph()` — Registers the 5 nodes and adds sequential edges `START → planner → researcher → source_verifier → analyst → writer → END`, then calls `workflow.compile()`.
   - `run_research(topic: str)` — Initializes `initial_state` and calls `research_graph.invoke(initial_state)`.
5. **How it works:** Compiles nodes and edges once at startup, then runs them in sequence for each research request.
6. **Connects to:** Imports `agents/state.py` and `agents/nodes.py`; imported by `backend/main.py` and `tests/test_agent_workflow.py`.
7. **Why required:** Orchestrates execution order and state passing across all 5 agents.
8. **Mentor explanation:** *"graph.py is the LangGraph orchestrator—it registers the 5 nodes, wires the exact `START → ... → END` pipeline, compiles it, and exposes `run_research()` to FastAPI."*

---

## 3. Backend Package (`backend/`)

### `backend/__init__.py`
1. **Exact file path:** `backend/__init__.py`
2. **Used for:** Python package marker for `backend/` (0 bytes).
3. **Connects to:** Enables `uvicorn backend.main:app` and test imports.
4. **Why required:** Standard package resolution.
5. **Mentor explanation:** *"Package marker enabling clean imports of `backend.main` and `backend.auth`."*

### `backend/auth.py`
1. **Exact file path:** `backend/auth.py`
2. **Used for:** Password hashing/verification, signed access token creation/verification, and strict RBAC enforcement.
3. **Contains:** Demo `USERS` store (`admin`, `analyst`, `viewer`) with salted PBKDF2-HMAC-SHA256 hashes, token crypto helpers, and identity resolver.
4. **Important functions/classes:**
   - `_hash_password()`, `verify_password()` — Uses `hashlib.pbkdf2_hmac("sha256", ..., 100_000)` + `hmac.compare_digest`.
   - `create_access_token()`, `verify_access_token()` — Builds and verifies base64url JSON payloads signed with HMAC-SHA256 (`AUTH_SECRET_KEY`) and expiration (`exp`).
   - `login_user(username, password)` — Returns `username`, `role`, and signed `token` (or `401`).
   - `resolve_identity(allowed_roles, authorization)` — Strictly requires `Authorization: Bearer <token>`, verifies token & claims (`401` on failure), and checks `role in allowed_roles` (`403` on failure). Never trusts `X-Role`.
5. **How it works:** Issues tamper-proof tokens on login and cryptographically verifies every protected API request.
6. **Connects to:** Imported by `backend/main.py` and `tests/test_api_and_database.py`.
7. **Why required:** Prevents unauthorized access and `X-Role` header spoofing.
8. **Mentor explanation:** *"auth.py hashes passwords with PBKDF2, signs login tokens with HMAC-SHA256, and strictly blocks missing/tampered/expired tokens with 401 and unauthorized roles with 403."*

### `backend/main.py`
1. **Exact file path:** `backend/main.py`
2. **Used for:** FastAPI REST API server connecting UI, auth/RBAC, LangGraph, and SQLite.
3. **Contains:** `FastAPI` app, `CORSMiddleware`, `initialize_db()` startup call, Pydantic schemas, and 6 routes.
4. **Important functions/classes:**
   - `LoginRequest`, `ResearchRequest` (Pydantic `BaseModel`s).
   - `home()` (`GET /`), `health()` (`GET /health`), `login()` (`POST /login`), `research()` (`POST /research`), `history()` (`GET /history`), `admin_users()` (`GET /admin/users`).
5. **How it works:** Validates JSON, enforces Bearer token RBAC via `resolve_identity()`, invokes `run_research()`, saves reports via `save_research()`, and returns clean JSON or HTTP errors (`400`, `401`, `403`, `422`, `500`).
6. **Connects to:** `backend/auth.py`, `agents/graph.py`, `memory/database.py`, called by `frontend/app.py` and `tests/`.
7. **Why required:** Core backend API layer.
8. **Mentor explanation:** *"main.py is our FastAPI server exposing 6 REST endpoints—keeping `/login` and `/health` public while protecting `/research`, `/history`, and `/admin/users` with Bearer RBAC."*

---

## 4. Frontend (`frontend/`)

### `frontend/app.py`
1. **Exact file path:** `frontend/app.py`
2. **Used for:** Interactive Streamlit web application (dark-navy theme, top navigation, no sidebar).
3. **Contains:** Custom CSS styling, `st.session_state` management, API helpers, and 4 authenticated views plus login screen.
4. **Important functions/classes:**
   - `get_headers()` — Sends `Authorization: Bearer <token>`.
   - `check_backend_health()` — Calls `GET /health` to show live Backend Online/Offline status.
   - `login_page()`, `top_navigation()`, `dashboard_page()`, `research_page()`, `history_page()`, `admin_page()`, plus `render_workflow()`, `render_sources()`, `normalize_result()`, `normalize_history()`.
5. **How it works:** Uses `API_URL` env var (default `http://127.0.0.1:8000`), stores login token/role in `st.session_state`, renders role-filtered navigation (hiding `Admin` for Analyst/Viewer), displays 4-tab reports, and supports `.md` downloads.
6. **Connects to:** Calls `backend/main.py` via HTTP `requests`; tested by `tests/test_frontend_ui.py`.
7. **Why required:** Provides the live user interface for the P4 demo.
8. **Mentor explanation:** *"app.py is our Streamlit command center—it authenticates via `/login`, stores the Bearer token in session state, checks backend health, runs research, shows history, and downloads Markdown reports."*

---

## 5. Persistence Package (`memory/`)

### `memory/__init__.py`
1. **Exact file path:** `memory/__init__.py`
2. **Used for:** Python package marker for `memory/` (0 bytes).
3. **Connects to:** Imported implicitly by `backend/main.py` and tests.
4. **Why required:** Package discovery.
5. **Mentor explanation:** *"Standard Python package marker for the database module."*

### `memory/database.py`
1. **Exact file path:** `memory/database.py`
2. **Used for:** Persistent SQLite storage of completed research reports per user.
3. **Contains:** `DB_PATH` (`memory/research.db`) and SQLite helper functions using `contextlib.closing`.
4. **Important functions/classes:**
   - `get_connection()` — Opens `sqlite3.connect(DB_PATH)`.
   - `initialize_db()` — Creates `research_history` table `(id, username, topic, report, created_at)`.
   - `save_research(username, topic, report)` — Inserts a report row with ISO timestamp using parameterized `?` SQL.
   - `get_history(username)` — Returns rows for that username ordered newest-first (`ORDER BY id DESC`).
5. **How it works:** Ensures connections commit and close cleanly on every call and isolates history by username.
6. **Connects to:** Called by `backend/main.py`; tested by `tests/test_api_and_database.py`.
7. **Why required:** Preserves research history across backend restarts.
8. **Mentor explanation:** *"database.py manages our SQLite `research_history` table so reports survive restarts, using parameterized SQL and per-user isolation."*

---

## 6. Documentation (`docs/`)

- **`docs/architecture.md`:** High-level system architecture, Mermaid graphs, tech stack, RBAC summary, SQLite vs LangGraph memory distinction, and limitations.
- **`docs/agent_workflow.md`:** Deep stage-by-stage breakdown of all 5 agents, `ResearchState`, sequential edges, and Source Verifier limitations.
- **`docs/design_decisions.md`:** Concise "Why X?" rationale for LangGraph, 5 agents, Gemini, DDGS, Requests, FastAPI, Streamlit, RBAC, SQLite, LangSmith, and fallbacks.
- **`docs/P4_EVALUATION_AUDIT.md`:** Complete audit snapshot of components, security hardening, and honest limitations.
- **`docs/P4_DEMO_SCRIPT.md`:** Step-by-step 10–15 minute live mentor demonstration guide.
- **`docs/P4_VIVA_QUESTIONS.md`:** 80 beginner-friendly technical viva questions and answers.
- **`docs/PROJECT_FILE_GUIDE.md`:** This complete file-by-file reference.
- **`docs/PROJECT_FOLDER_STRUCTURE.md`:** Clean repository folder tree and folder purpose guide.

---

## 7. Automated Tests (`tests/`) & CI (`.github/workflows/`)

- **`tests/test_agent_workflow.py`:** `test_complete_agent_workflow` — Tests full 5-node LangGraph run with mocked `DDGS`, `ask_ai`, and `requests.get`.
- **`tests/test_agent_nodes.py`:** 6 tests covering `planner`, `researcher` (filtering/plan/empty/exception), `source_verifier` (`200`/`404`/exception), `analyst`, and `writer` (AI + fallback).
- **`tests/test_auth.py`:** 6 tests verifying `admin`/`analyst`/`viewer` logins, invalid login (`401`), Admin token `200`, and Viewer token `403`.
- **`tests/test_rbac.py`:** 6 tests verifying Admin `200`, Viewer `403`, Analyst `403`, `X-Role: admin` spoofing `401`, missing token `401` on all protected routes, and `/health` `200`.
- **`tests/test_api_and_database.py`:** 5 tests verifying SQLite isolation (`tmp_path`), `/` & `/health`, token signature/expiration/tampering/claims/anti-spoofing, `/research` & `/history`, and `400`/`401`/`500` handling.
- **`tests/test_frontend_ui.py`:** 2 Streamlit `AppTest` tests verifying Admin full navigation + Bearer header injection and Viewer hidden Admin nav.
- **`.github/workflows/ci.yml`:** GitHub Actions pipeline running on Python `3.11` (`ubuntu-latest`) for pushes/PRs to `main` and `feature/**`—installs `requirements.txt`, compiles Python modules (`compileall`), and runs `python -m pytest -v`.
