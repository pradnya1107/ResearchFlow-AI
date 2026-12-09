
# Design Decisions

## Why LangGraph?
It provides explicit stateful workflows and node-based orchestration.

## Why multiple agents?
Each agent has a separate responsibility, making the workflow modular.

## Why Gemini?
It provides language generation and research analysis.

## Why FastAPI?
It provides backend endpoints and HTTP permission enforcement.

## Why RBAC?
Different users need different levels of access.

## Why SQLite?
It provides simple persistent storage without requiring a separate database server.

## Why LangSmith?
It helps inspect execution traces, latency and errors.

## Why fallback?
The application can demonstrate its workflow even when an external
LLM or search service is unavailable.
