# ResearchFlow AI — P4 Evaluation Audit

## 1. Executive Summary

This document records the verified state of **ResearchFlow AI** for the **(P4) LangGraph Agent Architecture, RBAC & Live Application Demo** evaluation.

- **Five-Agent Sequence:** `START → planner → researcher → source_verifier → analyst → writer → END` ([agents/graph.py](file:///c:/PBL%20Projects/ResearchFlow-AI/agents/graph.py))
- **Compilation Check:** `python -m compileall -q agents backend frontend memory` passes with exit code 0.
- **Automated Test Suite:** `python -m pytest -v` passes **26 tests** across 6 test files (mocking external Gemini/DDGS/HTTP calls).

---

## 2. Core Component Audit

### A. Multi-Agent LangGraph Pipeline (`agents/`)
- **`agents/state.py`:** Defines `ResearchState(TypedDict)` with `topic`, `plan`, `sources`, `findings`, `analysis`, `report`, and `steps`.
- **`agents/nodes.py`:**
  - `planner(state)`: Uses `ChatGoogleGenerativeAI` (`GEMINI_MODEL`, default `gemini-3.5-flash-lite`, `temperature=0.2`, `timeout=60`, `max_retries=1`) to create a 5–7 step plan, with a 6-step deterministic fallback when Gemini is unavailable.
  - `researcher(state)`: Incorporates both `topic` and the first step of `plan` across 3 `DDGS().text()` queries; filters for `https://`, non-empty title/domain, deduplication, and `blocked_terms`; caps at 8 sources; handles search errors/empty results without crashing.
  - `source_verifier(state)`: Extracts URLs via regex and checks `requests.get(..., timeout=8, allow_redirects=True)` for `status_code == 200`. **Important:** verifies HTTP reachability only, not factual truth or domain authority.
  - `analyst(state)`: Synthesizes findings, risks, solutions, and evidence gaps using Gemini (or returns a clear fallback notice).
  - `writer(state)`: Produces an 11-section Markdown report (or a structured fallback template).
- **`agents/graph.py`:** Builds and compiles a sequential `StateGraph(ResearchState)`. No conditional edges or LangGraph checkpointers are used.

### B. Backend & RBAC (`backend/`)
- **`backend/auth.py`:**
  - Stores demo users (`admin`, `analyst`, `viewer`) using salted PBKDF2-HMAC-SHA256 password hashes (`_hash_password`, `verify_password`).
  - `login_user()` validates credentials and issues an HMAC-SHA256 signed token (`create_access_token`) with expiration (`TOKEN_TTL_SECONDS`).
  - `resolve_identity()` **strictly requires** a valid `Authorization: Bearer <token>` header, verifying HMAC signature, expiration, username existence, and role consistency. `X-Role` / `X-Username` headers are never trusted (`401` if token missing/invalid/expired/tampered; `403` if role lacks permission).
- **`backend/main.py`:**
  - Exposes `GET /`, `GET /health`, `POST /login`, `POST /research`, `GET /history`, and `GET /admin/users`.
  - Configures `CORSMiddleware` via `CORS_ORIGINS`.
  - Enforces `admin`-only access on `GET /admin/users` (`200 OK` for `admin`; `403 Forbidden` for `analyst`, `viewer`, `guest`, or empty role).

### C. Frontend (`frontend/app.py`)
- Dark-navy Streamlit workspace with button-based top navigation (`Dashboard`, `Research Studio`, `History`, and `Admin` for admins only).
- Sends `Authorization: Bearer <token>` in `get_headers()`.
- Displays live backend connectivity status via `GET /health`.
- Every button (`Sign In`, `Logout`, nav tabs, `Open Research Studio`, `View Research History`, `Generate Research Report`, `Refresh Reports`, `Refresh Users`, and all `.md` `Download` buttons) performs its advertised action.
- Note: `st.status` displays a static 5-stage checklist while `POST /research` executes synchronously on the backend (not real-time streaming).

### D. Persistence (`memory/database.py`)
- Uses Python's built-in `sqlite3` (`memory/research.db`) with `contextlib.closing` to ensure connections always commit and close cleanly.
- Stores `(id, username, topic, report, created_at)` in `research_history` using parameterized SQL queries.
- Persistence is **application-level report history**, distinct from LangGraph per-run `ResearchState`, conversational LLM memory (not implemented), and LangGraph checkpointing (not implemented).

---

## 3. Honest Limitations & Guardrails

1. **Demo User Store:** User accounts (`admin`, `analyst`, `viewer`) live in a hardcoded 3-user dictionary in `backend/auth.py` (salted PBKDF2 hashes) rather than a persistent user database with password rotation/revocation.
2. **Viewer Role Scope:** Currently `viewer` can run `/research` and view their own `/history` (matching existing `docs/architecture.md` and `README.md`), while `/admin/users` is blocked with `403 Forbidden`.
3. **Accuracy Measurement:** No labeled ground-truth dataset or automated scoring script exists; therefore **numerical research accuracy is not established**.
4. **Cloud SQLite Persistence:** On Render free-tier containers, local `memory/research.db` resets on restarts/redeploys unless backed by a persistent disk or PostgreSQL.
5. **LangSmith & Render Verification:** Local `.env` has LangSmith variables configured, and `render.yaml` is prepared, but live LangSmith dashboard trace inspection and Render deployment must be verified externally with active network/account access.
