# ResearchFlow AI — P4 Technical Viva Question Bank (80 Questions)

Beginner-friendly, technically accurate answers grounded in the actual `ResearchFlow-AI` codebase.

---

## 1. Python & Core Design (Q1–Q6)

**Q1. What is `TypedDict` in `agents/state.py` and why use it?**
- **Answer:** `TypedDict` defines the exact keys and types (`topic: str`, `plan: List[str]`, etc.) of our shared dictionary `ResearchState` so LangGraph and every agent node share a consistent contract.
- **Project Example:** `agents/state.py` defines `ResearchState` passed into `StateGraph(ResearchState)` in `agents/graph.py`.

**Q2. Why does `memory/database.py` use `pathlib.Path(__file__).resolve().parent`?**
- **Answer:** It builds an absolute path to `memory/research.db` relative to `database.py`, so the app finds the same SQLite file regardless of which directory `uvicorn` or `pytest` starts from.
- **Project Example:** `DB_PATH = Path(__file__).resolve().parent / "research.db"` in `memory/database.py`.

**Q3. How does `contextlib.closing` help in `memory/database.py`?**
- **Answer:** In Python `sqlite3`, `with conn:` commits/rolls back transactions but does not close the connection. Wrapping `sqlite3.connect(DB_PATH)` in `contextlib.closing(...)` guarantees the file handle closes immediately after each query.

**Q4. Why do `agents/`, `backend/`, and `memory/` have `__init__.py` files?**
- **Answer:** They explicitly mark those folders as Python packages so imports like `from agents.graph import run_research` and `python -m pytest` resolve reliably.

**Q5. How are regex and `urlparse` used in `agents/nodes.py`?**
- **Answer:** `urlparse(url).netloc` checks that collected URLs have a valid domain in `researcher()`, while `re.search(r"https?://[^\s]+", source)` extracts clean URLs from formatted source strings in `source_verifier()`.

**Q6. Why are `os.getenv(...)` calls used across the project?**
- **Answer:** To read configuration (`GOOGLE_API_KEY`, `GEMINI_MODEL`, `API_URL`, `AUTH_SECRET_KEY`, `CORS_ORIGINS`) from environment variables or `.env` instead of hardcoding secrets in Python source files.

---

## 2. LangGraph, Shared State, Nodes & Edges (Q7–Q16)

**Q7. What is LangGraph?**
- **Answer:** LangGraph is a framework for building stateful, multi-step AI workflows as directed graphs where nodes are Python functions and edges define execution flow.
- **Project Example:** `agents/graph.py` builds a 5-node `StateGraph(ResearchState)`.

**Q8. Why did you use LangGraph instead of five plain Python functions?**
- **Answer:** LangGraph manages a unified `ResearchState`, provides automatic LangSmith trace hierarchies per node, and allows future upgrades like conditional retry loops or checkpointing without changing callers.

**Q9. Explain `StateGraph`, `START`, `END`, `compile()`, and `invoke()`.**
- **Answer:** `StateGraph(ResearchState)` creates the workflow builder; `START` and `END` mark entry and exit; `compile()` validates the graph into `research_graph`; `research_graph.invoke(initial_state)` executes all nodes sequentially and returns the final state dict.

**Q10. What is `ResearchState` and what fields does it hold?**
- **Answer:** `ResearchState` in `agents/state.py` holds 7 fields: `topic`, `plan`, `sources`, `findings`, `analysis`, `report`, and `steps`.

**Q11. How does state pass from one node to the next?**
- **Answer:** Each node receives the current `state` dictionary and returns a partial dictionary of keys to update. LangGraph merges those updates before invoking the next node.

**Q12. Does your graph use conditional edges or parallel execution?**
- **Answer:** No. `agents/graph.py` uses linear unconditional `add_edge()` calls: `START → planner → researcher → source_verifier → analyst → writer → END`.

**Q13. Does your graph use LangGraph checkpointing?**
- **Answer:** No. `workflow.compile()` is called without a `checkpointer` (`MemorySaver`/`SqliteSaver`). Persistent storage is handled separately at the end of a run by SQLite in `memory/database.py`.

**Q14. How does `steps` track agent progress?**
- **Answer:** Each node appends a short human-readable status message (`state.get("steps", []) + ["Planner Agent: research plan created"]`), which the UI displays under `Workflow Details`.

**Q15. What is the difference between a Node and an Edge?**
- **Answer:** A **Node** performs work (e.g., `planner` calling Gemini), while an **Edge** defines which node runs next (e.g., `workflow.add_edge("planner", "researcher")`).

**Q16. What is the difference between a Workflow and Orchestration?**
- **Answer:** The **workflow** is the blueprint of steps (`START → ... → END`), while **orchestration** is LangGraph's runtime engine executing nodes, merging `ResearchState`, and handling transitions.

---

## 3. Multi-Agent Systems, LLMs & Gemini (Q17–Q29)

**Q17. What is a multi-agent system?**
- **Answer:** A system where multiple specialized agents collaborate, each handling one focused subtask instead of one monolithic prompt doing everything.

**Q18. Explain the 5 agents in ResearchFlow AI.**
- **Answer:** (1) `Planner`: generates a 5–7 step plan; (2) `Researcher`: searches the web with DDGS; (3) `Source Verifier`: checks HTTP `200` URL accessibility; (4) `Analyst`: synthesizes findings and risks; (5) `Writer`: formats an 11-section Markdown report.

**Q19. What does the Planner Agent do?**
- **Answer:** `planner(state)` sends the topic to Gemini via `ask_ai()`, splits the returned lines into `plan`, and falls back to a 6-step generic plan if Gemini is unavailable.

**Q20. What does the Researcher Agent do?**
- **Answer:** `researcher(state)` uses `topic` and the first step of `plan` to run 3 `DDGS().text()` searches, filters for `https://`, removes duplicates and `blocked_terms`, and stores up to 8 formatted sources.

**Q21. What does the Source Verifier Agent do?**
- **Answer:** `source_verifier(state)` extracts each source's URL and sends `requests.get(url, timeout=8, allow_redirects=True)`. Only URLs returning `status_code == 200` are kept.

**Q22. Does Source Verifier guarantee a webpage is trustworthy or true?**
- **Answer:** No! HTTP `200` only proves the URL is technically reachable right now—not that the author is credible or facts are accurate.

**Q23. What does the Analyst Agent do?**
- **Answer:** `analyst(state)` combines `topic`, `plan`, and verified `sources` into a prompt asking Gemini for findings, risks, comparisons, solutions, and evidence gaps, writing the result to `analysis` and `findings`.

**Q24. What does the Writer Agent do?**
- **Answer:** `writer(state)` takes `topic`, `plan`, `analysis`, and `sources` and prompts Gemini to produce an 11-section report (Title through References), with a Markdown template fallback if Gemini fails.

**Q25. What is an LLM and which model is configured here?**
- **Answer:** A Large Language Model generates and analyzes text. `get_llm()` uses Google Gemini via `ChatGoogleGenerativeAI` (`GEMINI_MODEL`, defaulting to `gemini-3.5-flash-lite`).

**Q26. Why is `temperature=0.2` configured in `get_llm()`?**
- **Answer:** Low temperature reduces randomness, keeping analytical summaries and 11-section reports consistent and grounded rather than overly creative.

**Q27. How does `ask_ai()` handle Gemini responses and errors?**
- **Answer:** It handles both `str` and `list` content blocks from `response.content`, configures `timeout=60` and `max_retries=1`, and catches exceptions to return `None` so nodes fall back gracefully.

**Q28. What happens if Gemini API key is missing or quota fails?**
- **Answer:** `get_llm()` / `ask_ai()` returns `None`, and `planner`, `analyst`, and `writer` generate clearly labelled deterministic fallback content instead of crashing with HTTP 500.

**Q29. How is an Agent different from a Tool?**
- **Answer:** An **Agent** is a workflow stage (`researcher`, `source_verifier`) reading/updating state, whereas a **Tool** is an external utility (`DDGS().text()`, `requests.get()`) invoked by the agent.

---

## 4. DDGS & Python Requests (Q30–Q35)

**Q30. Why did you use DDGS instead of Google Custom Search or Tavily?**
- **Answer:** `ddgs` provides web search without requiring extra paid API keys or billing accounts, making local and CI/academic setups simple.

**Q31. How does `researcher` prevent duplicate or unwanted URLs?**
- **Answer:** It keeps a `seen_urls` set, requires `https://` and a valid `urlparse(url).netloc`, and skips snippets containing `blocked_terms` (`porn`, `xxx`, `casino`, `gambling`, `adult games`, `online betting`).

**Q32. What happens if DDGS returns empty results or throws an exception?**
- **Answer:** The `try/except` block logs the error and returns `sources: []` (no fake sources are fabricated). `analyst` and `writer` then note that no verified external sources were retrieved.

**Q33. Why does `source_verifier` set `timeout=8` and a `User-Agent` header?**
- **Answer:** `timeout=8` stops slow websites from hanging the workflow, and a `User-Agent` header helps avoid immediate blocks from servers that reject empty Python client headers.

**Q34. What happens if a valid website returns HTTP `403` to `source_verifier`?**
- **Answer:** Because `source_verifier` strictly checks `response.status_code == 200`, bot-protected sites returning `403` are excluded from `verified_sources`—a known limitation of automated HTTP checks.

**Q35. Does `researcher` scrape full webpage HTML?**
- **Answer:** No, it collects the `title`, `href`, and search snippet `body` returned by DDGS.

---

## 5. FastAPI, REST APIs & HTTP Status Codes (Q36–Q45)

**Q36. What is FastAPI and why use it?**
- **Answer:** FastAPI is a modern Python web framework that validates JSON via Pydantic models (`LoginRequest`, `ResearchRequest`), extracts headers cleanly, and generates Swagger docs at `/docs`.

**Q37. List all endpoints in `backend/main.py`.**
- **Answer:** `GET /`, `GET /health`, `POST /login`, `POST /research`, `GET /history`, and `GET /admin/users`.

**Q38. Why is `/research` a `POST` request and `/history` a `GET` request?**
- **Answer:** `POST /research` submits a payload to execute work and create a new record in SQLite, while `GET /history` safely retrieves existing records.

**Q39. Explain HTTP `200`, `400`, `401`, `403`, `422`, and `500` in this project.**
- **Answer:**
  - `200 OK`: Successful request (e.g., valid login, admin accessing `/admin/users`).
  - `400 Bad Request`: Empty/whitespace topic submitted to `POST /research`.
  - `401 Unauthorized`: Invalid username/password in `/login`, or invalid/expired Bearer token.
  - `403 Forbidden`: Valid user role lacks permission (e.g., Viewer accessing `GET /admin/users`).
  - `422 Unprocessable Entity`: Malformed/missing JSON fields rejected by Pydantic.
  - `500 Internal Server Error`: Unexpected workflow or database exception caught in `/research` or `/history`.

**Q40. What is the difference between `401` and `403`?**
- **Answer:** `401` means **authentication failed** (identity invalid/unknown); `403` means **authorization failed** (identity/role known, but permission denied).

**Q41. Why does `backend/main.py` include `CORSMiddleware`?**
- **Answer:** CORS headers allow cross-origin browser clients (or separate Render origins) to communicate safely with the FastAPI backend.

**Q42. What does `GET /health` do?**
- **Answer:** Returns `{"status": "healthy"}` (`200 OK`) so Render health checks, tests, and the Streamlit UI can confirm the backend is reachable.

**Q43. How does `backend/main.py` invoke LangGraph?**
- **Answer:** `POST /research` imports `run_research` from `agents/graph.py`, calls `run_research(clean_topic)`, saves `result["report"]` via `save_research()`, and returns the JSON response.

**Q44. Why does `POST /research` validate `if not clean_topic:` even though Pydantic checks `topic: str`?**
- **Answer:** Pydantic accepts whitespace like `"   "` as a valid string, so `.strip()` prevents wasting Gemini/DDGS calls on blank topics.

**Q45. How does FastAPI map `x_role: str = Header(default="")`?**
- **Answer:** FastAPI automatically converts underscores to hyphens (`X-Role`) and reads that HTTP header case-insensitively.

---

## 6. RBAC, Authentication & Security (Q46–Q54)

**Q46. What is Authentication vs Authorization?**
- **Answer:** **Authentication** verifies who you are (`POST /login` checking username + PBKDF2 password hash and issuing a signed Bearer token, returning `401` on failure). **Authorization** checks what your verified role is allowed to do (`resolve_identity` blocking Viewer/Analyst from `/admin/users` with `403`).

**Q47. What is RBAC and what are the three roles here?**
- **Answer:** Role-Based Access Control assigns permissions by role: `admin` (Research, History, Admin Users), `analyst` (Research, History), and `viewer` (Research, History—blocked from Admin Users).

**Q48. How are demo passwords stored in `backend/auth.py`?**
- **Answer:** Using salted **PBKDF2-HMAC-SHA256** (`hashlib.pbkdf2_hmac`, 100,000 iterations) and verified in constant time with `hmac.compare_digest`—never stored as raw plaintext strings in `USERS`.

**Q49. How do signed tokens work in `backend/auth.py`?**
- **Answer:** `create_access_token` base64-encodes `{"sub": username, "role": role, "exp": ...}` and signs it with HMAC-SHA256 using `AUTH_SECRET_KEY`. `verify_access_token` verifies the signature and expiration.

**Q50. How does the backend prevent `X-Role` header spoofing?**
- **Answer:** The backend completely ignores `X-Role` and `X-Username` headers and strictly requires a valid `Authorization: Bearer <token>` header. Sending `X-Role: admin` without a valid token returns `401 Unauthorized`, and sending a Viewer Bearer token alongside `X-Role: admin` still returns `403 Forbidden`.

**Q51. How does `resolve_identity()` validate every protected request?**
- **Answer:** It checks that the `Authorization` header starts with `Bearer `, verifies the HMAC-SHA256 signature, checks `exp > time.time()`, confirms the `sub` username exists in `USERS` with a matching `role`, and checks `role in allowed_roles` (`403` if disallowed).

**Q52. How is a Viewer prevented from accessing Admin features?**
- **Answer:** Both in UI (`frontend/app.py` hides the `Admin` tab unless `role == "admin"`) and in backend (`GET /admin/users` rejects `viewer` with `403 Forbidden`).

**Q53. Does `GET /admin/users` expose password hashes?**
- **Answer:** No. It returns only `{"username": name, "role": data["role"]}` for each user.

**Q54. What happens if someone sends a tampered Bearer token?**
- **Answer:** `verify_access_token()` detects the HMAC signature mismatch and immediately raises `401 Unauthorized`.

---

## 7. Streamlit Frontend (Q55–Q60)

**Q55. Why use Streamlit for the frontend?**
- **Answer:** Streamlit lets Python developers build an interactive multi-page dashboard, forms, tabs, and file downloads quickly without writing a separate React codebase.

**Q56. How does `st.session_state` work in `frontend/app.py`?**
- **Answer:** Streamlit reruns `app.py` from top to bottom on every interaction; `st.session_state` persists `logged_in`, `username`, `role`, `token`, `page`, and `last_result` across reruns.

**Q57. How does `frontend/app.py` check backend connectivity?**
- **Answer:** `check_backend_health()` calls `GET {API}/health` with a 3-second timeout and shows `Online` or `Offline` on both the Login screen and Dashboard.

**Q58. How does report downloading work in Streamlit?**
- **Answer:** `st.download_button(..., data=report, file_name="research_report.md", mime="text/markdown")` exports the Markdown report directly from the browser.

**Q59. Does `research_page()` show live real-time streaming from LangGraph?**
- **Answer:** No. `st.status` shows the 5 pipeline stages as static context while the frontend waits for the synchronous `POST /research` HTTP response.

**Q60. How does `frontend/app.py` prevent XSS when displaying usernames?**
- **Answer:** It wraps dynamic values in `html.escape(...)` before rendering inside HTML `st.markdown(..., unsafe_allow_html=True)` blocks.

---

## 8. SQLite & Persistence (Q61–Q65)

**Q61. Why choose SQLite for ResearchFlow AI?**
- **Answer:** Built into Python (`sqlite3`), requires zero external database server setup locally, and persists reports to `memory/research.db` across restarts.

**Q62. Describe the `research_history` table schema.**
- **Answer:** Columns: `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`), `username` (`TEXT`), `topic` (`TEXT`), `report` (`TEXT`), `created_at` (`TEXT`).

**Q63. How does `memory/database.py` prevent SQL injection?**
- **Answer:** All `INSERT` and `SELECT` queries use parameterized `?` placeholders (`(clean_user, topic, report, ...)`), never string concatenation.

**Q64. Can Viewer read Admin's research history?**
- **Answer:** No. `get_history(username)` filters with `WHERE username = ? ORDER BY id DESC`, isolating reports per user.

**Q65. What is the difference between SQLite history and LangGraph memory?**
- **Answer:** SQLite persists completed reports across app restarts. LangGraph's `ResearchState` exists only in RAM during one `invoke()` execution. Agents do not have multi-turn conversational memory.

---

## 9. LangSmith & Environment Variables (Q66–Q69)

**Q66. What is LangSmith?**
- **Answer:** LangChain's observability platform that records traces, node latencies, prompts, responses, and errors when `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_API_KEY` are configured.

**Q67. How do you explain Trace vs Span in LangSmith?**
- **Answer:** A **Trace** is one entire `run_research()` invocation; **Spans (Runs)** are individual child steps inside it (`planner`, `ChatGoogleGenerativeAI`, `researcher`, `source_verifier`, `analyst`, `writer`).

**Q68. What are environment variables and why use `.env`?**
- **Answer:** Key-value settings injected into the process environment. Storing secrets in `.env` (which is in `.gitignore`) keeps API keys out of GitHub.

**Q69. How do you verify LangSmith tracing truthfully?**
- **Answer:** Configure `.env`, run a live research request with internet access, and inspect the trace inside the `ResearchFlow-AI` project on `smith.langchain.com`. Never invent trace IDs offline.

---

## 10. Pytest, Mocking, Git, GitHub Actions & Render (Q70–Q80)

**Q70. What is Pytest and how many tests does ResearchFlow AI have?**
- **Answer:** Pytest is our automated test runner (`python -m pytest -v`). The suite has **26 passing tests** across 6 files covering agents, fallbacks, auth, token expiration/tampering, `X-Role` spoofing rejection (`401`/`403`), API endpoints, Streamlit UI navigation, and SQLite isolation.

**Q71. What is mocking (`monkeypatch`) and why use it?**
- **Answer:** Replacing external services (`DDGS`, `ask_ai`, `requests.get`, `run_research`) with controlled fakes during tests so CI runs fast, offline, and deterministically without spending API credits.

**Q72. How do database tests avoid polluting `memory/research.db`?**
- **Answer:** The `isolated_db` fixture uses pytest's `tmp_path` and `monkeypatch.setattr(database, "DB_PATH", test_db)` so tests run against a temporary database.

**Q73. What does GitHub Actions `.github/workflows/ci.yml` do?**
- **Answer:** On every push/PR to `main` or `feature/**`, it runs Python 3.11 on Ubuntu, installs `requirements.txt`, compiles all Python packages (`compileall`), and runs `python -m pytest -v`.

**Q74. Why use `python -m pytest -v` in CI?**
- **Answer:** Running Pytest as a Python module ensures the repository root is on `sys.path`, preventing `ModuleNotFoundError` for `agents`, `backend`, or `memory`.

**Q75. Explain how Git branches and `.gitignore` were used.**
- **Answer:** Development used `feature/*` branches merged into `main` via Pull Requests, while `.gitignore` excludes `venv/`, `.env`, `*.db`, and `__pycache__/`.

**Q76. How is Render configured to run both backend and frontend from one repo?**
- **Answer:** `render.yaml` defines two web services from the same repo: `researchflow-backend` (`uvicorn backend.main:app --host 0.0.0.0 --port $PORT`) and `researchflow-frontend` (`streamlit run frontend/app.py --server.address 0.0.0.0 --server.port $PORT`) linked via `API_URL`.

**Q77. What is the SQLite limitation on Render free tier?**
- **Answer:** Free-tier containers have ephemeral filesystems, so `memory/research.db` is wiped on container restarts/redeploys unless upgraded to a persistent disk or PostgreSQL.

**Q78. Can you claim 95% accuracy for ResearchFlow AI?**
- **Answer:** No. Without a labeled evaluation dataset and measured benchmark metrics, no numerical accuracy percentage should be claimed.

**Q79. What are the biggest limitations of ResearchFlow AI?**
- **Answer:** (1) Sequential execution without conditional retry loops, (2) snippets instead of full webpage scraping, (3) HTTP 200 reachability != fact checking, (4) hardcoded 3-user demo store without DB user management/token revocation, (5) ephemeral SQLite on free cloud hosting.

**Q80. What is your roadmap for production readiness?**
- **Answer:** Add a persistent user database + token revocation, enforce read-only Viewer role, migrate SQLite to PostgreSQL, stream live agent progress via SSE, and add an automated faithfulness/citation evaluation suite.
