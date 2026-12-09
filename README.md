# ResearchFlow AI
### Multi-Agent AI Research Assistant using LangGraph, Gemini, FastAPI & Streamlit

ResearchFlow AI is an AI-powered research assistant that automates research tasks through a multi-agent workflow. It uses LangGraph to coordinate five specialized agents and generates structured research reports using Google Gemini and web search.

## 1. Project Overview

ResearchFlow AI helps users research a topic, collect relevant web sources, verify source availability, analyze findings, and generate a final report.

### Key Features

- Five-agent LangGraph architecture
- Google Gemini LLM integration
- DuckDuckGo web search integration
- Source URL accessibility verification
- AI-generated research analysis and reports
- FastAPI backend
- Streamlit interactive frontend
- Role-Based Access Control (RBAC) demo
- SQLite research history
- LangSmith tracing configuration
- GitHub Actions CI workflow
- Report download functionality

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Agent Orchestration | LangGraph |
| LLM | Google Gemini |
| Search | DuckDuckGo Search |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | SQLite |
| Tracing | LangSmith |
| Testing | Pytest |
| CI/CD | GitHub Actions |

## 3. Multi-Agent Architecture

The application uses five specialized agents.

1. **Planner Agent:** Creates a structured research plan based on the user's topic.
2. **Researcher Agent:** Searches the web and collects relevant information and source URLs.
3. **Source Verifier Agent:** Checks whether collected source URLs are accessible.
4. **Analyst Agent:** Analyzes the collected research information.
5. **Writer Agent:** Generates the final structured research report.

### Agent Workflow

```mermaid
flowchart TD
    A([User Research Topic]) --> B[Planner Agent]
    B --> C[Researcher Agent]
    C --> D[Source Verifier Agent]
    D --> E[Analyst Agent]
    E --> F[Writer Agent]
    F --> G[Final Research Report]
```

## 4. Application Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Frontend]
    UI --> API[FastAPI Backend]
    API --> AUTH[Authentication and RBAC]
    AUTH --> GRAPH[LangGraph Workflow]
    GRAPH --> P[Planner]
    P --> R[Researcher]
    R --> V[Source Verifier]
    V --> A[Analyst]
    A --> W[Writer]
    W --> DB[(SQLite Research History)]
    W --> API
    API --> UI
    UI --> REPORT[Research Report Download]
    GRAPH -.-> LS[LangSmith Tracing]
    R -.-> SEARCH[DuckDuckGo Search]
    P -.-> GEMINI[Google Gemini]
    A -.-> GEMINI
    W -.-> GEMINI
```

## 5. Role-Based Access Control

The project demonstrates three user roles.

| Role | Permissions |
|---|---|
| Admin | Research, history, and admin user access |
| Analyst | Research and history |
| Viewer | Research and history |

Admin-only routes reject unauthorized roles with HTTP 403.

**Security note:** The current RBAC implementation is a demonstration using role headers. It is not production-grade authentication. Production deployment should use secure authentication, signed tokens, password hashing, and server-side authorization.

## 6. Project Structure

```text
ResearchFlow-AI/
│
├── agents/
│   ├── __init__.py
│   ├── graph.py
│   ├── nodes.py
│   └── state.py
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   └── auth.py
│
├── frontend/
│   └── app.py
│
├── memory/
│   └── database.py
│
├── tests/
│   ├── test_agent_workflow.py
│   ├── test_auth.py
│   └── test_rbac.py
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## 7. Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Google Gemini API key

### Clone Repository

```bash
git clone https://github.com/pradnya1107/ResearchFlow-AI.git
cd ResearchFlow-AI
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment (Windows)

```cmd
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=ResearchFlow-AI
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

Never commit `.env` or expose API keys publicly.

## 8. Run the Application

### Start FastAPI Backend

```bash
uvicorn backend.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Start Streamlit Frontend

Open another terminal:

```bash
streamlit run frontend/app.py
```

Application URL:

http://localhost:8501

## 9. Demo Login Credentials

| Role | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Analyst | analyst | analyst123 |
| Viewer | viewer | viewer123 |

These are demonstration credentials only. Do not use them in production.

## 10. Testing

Run the test suite:

```bash
python -m pytest -v
```

Latest local test result:

**12 tests passed.**

The tests cover the agent workflow, login authentication, role permissions, and health endpoint.

## 11. LangSmith Tracing

LangSmith is configured to trace LLM and workflow execution when valid API credentials and tracing settings are provided.

Set the environment variables in `.env`, execute a research task, and inspect the `ResearchFlow-AI` project in LangSmith.

Tracing should be verified in the LangSmith dashboard before claiming successful trace capture.

## 12. GitHub Repository

Repository:

https://github.com/pradnya1107/ResearchFlow-AI

The project uses feature branches, commits, pull requests, and GitHub Actions CI checks.

## 13. Future Improvements

- Production-grade JWT authentication
- Secure password hashing
- Public cloud deployment
- Improved source credibility verification
- Real-time agent execution progress
- More advanced research analytics
- Enhanced report export formats

## 14. Conclusion

ResearchFlow AI demonstrates how multiple specialized AI agents can collaborate through LangGraph to automate research. By integrating Gemini, web search, FastAPI, Streamlit, SQLite, and LangSmith, the project provides an end-to-end AI research application with a role-based demonstration workflow.