
# Agent Workflow

```mermaid
flowchart TD
    A([Start]) --> B[Planner]
    B --> C[Researcher]
    C --> D[Analyst]
    D --> E[Writer]
    E --> F[Save Report]
    F --> G([End])
```

## Agent Responsibilities

1. Planner: Creates research steps.
2. Researcher: Searches for information.
3. Analyst: Evaluates findings.
4. Writer: Creates the final report.

## Fallback Strategy

- If Gemini is unavailable, use deterministic demo responses.
- If web search fails, use clearly labelled fallback data.
- If an API request fails, display an error.
