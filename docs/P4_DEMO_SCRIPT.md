# ResearchFlow AI — P4 Live Mentor Demonstration Script (10–15 Minutes)

## Pre-Demo Preparation
1. Open Terminal 1 in `C:\PBL Projects\ResearchFlow-AI`:
   ```cmd
   venv\Scripts\activate
   uvicorn backend.main:app --reload
   ```
2. Open Terminal 2 in `C:\PBL Projects\ResearchFlow-AI`:
   ```cmd
   venv\Scripts\activate
   streamlit run frontend/app.py
   ```
3. Keep open in browser tabs:
   - Streamlit UI: `http://localhost:8501`
   - FastAPI Swagger UI: `http://127.0.0.1:8000/docs`
   - GitHub Repo: `https://github.com/pradnya1107/ResearchFlow-AI`
   - LangSmith Project: `ResearchFlow-AI` (if network + credentials are active)

---

## 18-Step Demonstration Sequence

### Step 1: Introduce ResearchFlow AI (1 min)
- **Show:** Streamlit Login Screen (`http://localhost:8501`), pointing out the live `Backend API: Online` indicator.
- **Say:** "ResearchFlow AI is a five-agent research automation platform built with LangGraph, Google Gemini, DuckDuckGo (`ddgs`), FastAPI RBAC, SQLite, and Streamlit."

### Step 2: Explain the Problem It Solves (30 sec)
- **Say:** "Manual research across planning, searching, filtering dead links, synthesizing findings, and formatting structured reports is slow, while a single LLM prompt risks ungrounded claims and broken URLs."

### Step 3: Show the Architecture (1 min)
- **Show:** System Architecture Mermaid diagram in `README.md` or `docs/architecture.md`.
- **Say:** "The Streamlit frontend calls our FastAPI backend over HTTP using an HMAC-SHA256 signed Bearer token. FastAPI verifies the token signature, expiration, and RBAC permissions, runs the sequential 5-node LangGraph pipeline, saves the report to SQLite, and returns structured results."

### Step 4: Log in as Admin (30 sec)
- **Action:** Enter `admin` / `admin123` and click **Sign In →**.
- **Show:** `SIGNED IN AS admin ADMIN` in header and the 4 navigation buttons (`Dashboard`, `Research Studio`, `History`, `Admin`).

### Step 5: Show the Admin Dashboard & Admin Console (1 min)
- **Action:** Point to Dashboard metric cards (`05` AI Agents, Saved Reports, `ADMIN`, `Online` Backend Status) and Role Permissions banner. Click **Admin** tab (`GET /admin/users` -> `200 OK` user table) and click **Refresh Users**.
- **Say:** "Admin receives HTTP 200 on `/admin/users` and can inspect registered platform accounts (without exposing password hashes)."

### Step 6: Log in as Analyst (30 sec)
- **Action:** Click **Logout**, then sign in with `analyst` / `analyst123`.
- **Show:** Notice the **Admin** button is hidden from navigation, and the Dashboard displays Analyst permissions.

### Step 7: Submit a Live Research Topic (1 min)
- **Action:** Click **Open Research Studio →** (or **Research Studio** nav button). Enter `"Zero Trust Architecture in Cloud Security"` and click **🚀 Generate Research Report**.
- **Point out:** The `st.status` box lists the 5 backend stages while `POST /research` runs synchronously. Switch briefly to Terminal 1 to show live agent print logs (`Planner Agent started...`, `Accessible: ...`, `Writer Agent started...`).

### Step 8: Explain All Five Agents (1.5 min)
- **Show:** `agents/graph.py` & `agents/nodes.py` (or the 5-agent Mermaid diagram).
- **Say:**
  1. **Planner:** Uses Gemini to build a 5–7 step `plan`.
  2. **Researcher:** Uses `topic` + `plan` focus with `ddgs` to gather up to 8 unique `https://` sources.
  3. **Source Verifier:** Uses `requests.get()` to retain HTTP `200` reachable URLs (reachability, not factual truth).
  4. **Analyst:** Uses Gemini to synthesize findings, risks, and evidence gaps.
  5. **Writer:** Uses Gemini to format an 11-section Markdown report.

### Step 9: Show the Generated Research Report (1 min)
- **Action:** Inspect all 4 tabs in Research Studio: `Final Report`, `Research Plan`, `Sources` (clickable `Open source ↗` links), and `Analysis & Agents` (`Workflow Details` steps).

### Step 10: Download the Report (20 sec)
- **Action:** Click **⬇️ Download Research Report** to download `research_report.md` and briefly open/confirm the downloaded Markdown file.

### Step 11: Show Research History (45 sec)
- **Action:** Click **History** in top navigation -> click **🔄 Refresh Reports** -> expand the newly saved report -> click **⬇️ Download Report**.
- **Say:** "Reports are stored in SQLite (`memory/research.db`) per username so they survive backend restarts."

### Step 12: Log in as Viewer (30 sec)
- **Action:** Click **Logout**, then log in as `viewer` / `viewer123`.
- **Show:** Viewer sees Dashboard, Research Studio, and their own History, with Admin navigation hidden.

### Step 13: Demonstrate Restricted Admin Access (30 sec)
- **Say:** "Hiding UI tabs alone is not security—the backend must enforce authorization on `/admin/users`."

### Step 14: Show the Actual HTTP 403 Response & Anti-Spoofing (1 min)
- **Action (PowerShell or Swagger `/docs`):**
  1. First, prove `X-Role` spoofing fails without a valid Bearer token (`401 Unauthorized`):
     ```powershell
     Invoke-WebRequest -Uri "http://127.0.0.1:8000/admin/users" -Headers @{"X-Role"="admin"}
     ```
  2. Next, log in as `viewer` to obtain a valid Viewer Bearer token and call `GET /admin/users` (even with `X-Role: admin` added) -> show **HTTP `403 Forbidden`**:
     ```powershell
     $v = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/login" -ContentType "application/json" -Body '{"username":"viewer","password":"viewer123"}'
     Invoke-WebRequest -Uri "http://127.0.0.1:8000/admin/users" -Headers @{Authorization="Bearer $($v.token)"; "X-Role"="admin"}
     ```
  3. Contrast with `admin` token -> **HTTP `200 OK`**.

### Step 15: Explain SQLite Storage (45 sec)
- **Show:** `memory/database.py`.
- **Say:** "`research_history` stores `(id, username, topic, report, created_at)` with parameterized SQL queries. This is persistent report history, separate from LangGraph's in-run `ResearchState`."

### Step 16: Show LangSmith Trace Evidence (45 sec)
- **Show:** LangSmith dashboard (`ResearchFlow-AI` project) if online, showing the parent `LangGraph` trace and child runs for each agent and `ChatGoogleGenerativeAI`. *(If offline, explain `.env` configuration and how live runs emit traces.)*

### Step 17: Explain Render Deployment (45 sec)
- **Show:** `render.yaml`.
- **Say:** "One GitHub repo powers two Render web services: backend (`uvicorn backend.main:app --host 0.0.0.0 --port $PORT`) and frontend (`streamlit run frontend/app.py --server.address 0.0.0.0 --server.port $PORT`), connected via `API_URL`."

### Step 18: Explain Limitations & Future Improvements (1 min)
- **Say:**
  - Honest limitations: 3-account hardcoded demo user store in `backend/auth.py` (though PBKDF2-hashed and protected by signed Bearer tokens); `source_verifier` checks HTTP 200 reachability only; SQLite on Render free tier is ephemeral; no numerical accuracy benchmark exists yet.
  - Future scope: persistent user DB + token revocation, read-only Viewer role option, PostgreSQL, SSE streaming progress, and full-page scraping + evaluation harness.
