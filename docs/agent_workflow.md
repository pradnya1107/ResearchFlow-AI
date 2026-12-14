
# ResearchFlow AI — Five-Agent Workflow

## 1. Purpose

This document explains how ResearchFlow AI processes a research topic through five specialized agents using LangGraph.

Each agent has one primary responsibility. The output produced by one stage becomes available to the following stages through the shared ResearchState.

## 2. Complete Workflow Diagram

```mermaid
flowchart TD
    S([START]) --> I[Receive Research Topic]
    I --> P[1. Planner Agent]
    P --> R[2. Researcher Agent]
    R --> V[3. Source Verifier Agent]
    V --> A[4. Analyst Agent]
    A --> W[5. Writer Agent]
    W --> O[Final Research Report]
    O --> E([END])

    P -.->|Research plan| R
    R -.->|Collected sources| V
    V -.->|Accessible sources| A
    A -.->|Analysis and findings| W
```

## 3. Detailed Agent Responsibilities

### Stage 1 — Planner Agent

**Function:** `planner(state)`

**Purpose:** Convert the user's research topic into a structured research plan.

**Input:**

- Research topic.
- Current ResearchState.

**Processing:**

1. Reads the research topic from state.
2. Uses the Gemini LLM to prepare a research plan.
3. Organizes the topic into research tasks or subtopics.
4. Returns the generated plan as a state update.

**Output field:** `plan`

**Example topic:**

`Risks of Cloud Computing`

**Illustrative plan:**

1. Understand cloud computing.
2. Identify cloud security risks.
3. Investigate data privacy concerns.
4. Examine service availability risks.
5. Study compliance challenges.
6. Explore risk mitigation strategies.

**Next stage:** Researcher Agent.

---

### Stage 2 — Researcher Agent

**Function:** `researcher(state)`

**Purpose:** Discover relevant information and collect web search results.

**Input:**

- Research topic.
- Research plan.

**Technology:** DDGS.

**Processing:**

1. Reads the topic and plan.
2. Creates search queries based on the research requirements.
3. Uses DDGS to search the internet.
4. Collects available search results.
5. Applies the implemented source filtering.
6. Stores the collected results in state.

The inspected implementation uses up to three search queries and collects a maximum of eight sources. It also filters duplicate URLs and applies HTTPS and unwanted-result checks.

**Output field:** `sources`

**Illustrative result:**

```text
Source 1: Cloud security information
Source 2: Data privacy information
Source 3: Cloud availability information
```

These are example descriptions, not actual search results.

**Next stage:** Source Verifier Agent.

---

### Stage 3 — Source Verifier Agent

**Function:** `source_verifier(state)`

**Purpose:** Check whether the collected source URLs are accessible.

**Input:**

- Sources returned by Researcher.

**Technology:** Python Requests.

**Processing:**

1. Reads each collected source URL.
2. Sends an HTTP request using Requests.
3. Checks the response status.
4. Retains sources that pass the implemented HTTP status check.
5. Updates the source collection in ResearchState.
6. Records its execution step where implemented.

**Output field:** Updated `sources`

**Illustrative example:**

| Source | HTTP response | Outcome |
|---|---:|---|
| Source A | 200 | Retained |
| Source B | 404 | Filtered out |
| Source C | 200 | Retained |

**Important distinction:**

An HTTP 200 response indicates that a server successfully responded to the request. It does not prove that:

- The source is academically reliable.
- The author is an expert.
- The content is factually correct.
- The information is current.

Therefore, this stage is an accessibility check, not a complete factual verification system.

**Next stage:** Analyst Agent.

---

### Stage 4 — Analyst Agent

**Function:** `analyst(state)`

**Purpose:** Interpret the collected research information and produce findings.

**Input:**

- Research topic.
- Research plan.
- Available sources.

**Technology:** Gemini LLM.

**Processing:**

1. Reads the research topic and available source information.
2. Sends the relevant information to Gemini.
3. Requests analysis of the collected information.
4. Organizes the important points and findings.
5. Returns the analysis and findings as state updates.

**Output fields:**

- `analysis`
- `findings`

**Illustrative analysis:**

For the topic "Risks of Cloud Computing":

- Data security: Unauthorized access can expose sensitive information.
- Privacy: Poor access controls can expose private data.
- Availability: Cloud outages can interrupt services.
- Vendor lock-in: Migration between providers may be difficult.
- Compliance: Organizations must satisfy applicable regulations.

These are illustrative findings, not independently verified research conclusions.

**Next stage:** Writer Agent.

---

### Stage 5 — Writer Agent

**Function:** `writer(state)`

**Purpose:** Generate a structured final research report.

**Input:**

- Research topic.
- Research plan.
- Available sources.
- Analysis.
- Findings.

**Technology:** Gemini LLM.

**Processing:**

1. Reads the available research information from state.
2. Sends the relevant content to Gemini.
3. Requests a structured report.
4. Organizes the result into readable sections.
5. Returns the final report in ResearchState.

**Output field:** `report`

**Illustrative report structure:**

1. Title
2. Introduction
3. Research Plan or Methodology
4. Collected Information
5. Analysis
6. Key Findings
7. Recommendations
8. Conclusion
9. References

The exact report sections depend on the prompt and the generated response.

**Final stage:** The completed state is returned by the LangGraph invocation to the backend.

## 4. How LangGraph Connects the Agents

The workflow is defined in `agents/graph.py`.

The graph registers five nodes:

```python
workflow.add_node("planner", planner)
workflow.add_node("researcher", researcher)
workflow.add_node("source_verifier", source_verifier)
workflow.add_node("analyst", analyst)
workflow.add_node("writer", writer)
```

It connects them in this sequence:

```python
workflow.add_edge(START, "planner")
workflow.add_edge("planner", "researcher")
workflow.add_edge("researcher", "source_verifier")
workflow.add_edge("source_verifier", "analyst")
workflow.add_edge("analyst", "writer")
workflow.add_edge("writer", END)
```

The graph is compiled and invoked with an initial state.

The implemented flow is sequential. It does not currently document parallel execution or conditional routing.

## 5. Shared State and Data Flow

The shared state schema is defined in `agents/state.py`.

The initial state created by the graph contains:

```python
initial_state = {
    "topic": topic,
    "plan": [],
    "sources": [],
    "findings": "",
    "analysis": "",
    "report": "",
    "steps": []
}
```

### State field responsibilities

| Field | Purpose | Workflow stage |
|---|---|---|
| `topic` | Original user input | Initial input |
| `plan` | Research tasks | Planner |
| `sources` | Collected and filtered sources | Researcher and Verifier |
| `analysis` | Detailed interpretation | Analyst |
| `findings` | Key findings | Analyst |
| `report` | Final generated report | Writer |
| `steps` | Execution-step descriptions | Workflow nodes |

### Data flow

```mermaid
flowchart TD
    T["topic"] --> P["Planner"]
    P --> PL["plan"]
    PL --> R["Researcher"]
    T --> R
    R --> S["sources"]
    S --> V["Source Verifier"]
    V --> FS["filtered sources"]
    FS --> A["Analyst"]
    A --> AN["analysis"]
    A --> FN["findings"]
    AN --> W["Writer"]
    FN --> W
    PL --> W
    FS --> W
    W --> REP["report"]
```

All fields belong to the shared state. The diagram illustrates the conceptual data dependencies; it does not imply that every field is independently passed as a function argument.

## 6. Tools and LLM Responsibilities

| Stage | Technology | Responsibility |
|---|---|---|
| Planner | Gemini | Research planning |
| Researcher | DDGS | Web search |
| Source Verifier | Requests | URL accessibility checks |
| Analyst | Gemini | Information analysis |
| Writer | Gemini | Report generation |
| Orchestration | LangGraph | Node execution and state management |

Gemini is not the web search engine. DDGS performs search discovery.

LangGraph is not the LLM. It coordinates the workflow.

Requests does not determine whether a source is factually correct. It checks HTTP accessibility.

## 7. Workflow Execution and Step Tracking

The `steps` field stores workflow execution descriptions where the agent nodes update it.

These descriptions can help the application show which workflow activities were performed.

They should not be confused with:

- Full internal LLM reasoning.
- A guaranteed live streaming trace.
- A complete record of every tool call.
- A verified LangSmith trace.

LangSmith tracing is a separate observability feature and must be confirmed by inspecting actual traces in the configured LangSmith project.

## 8. Error Handling and Limitations

The workflow contains implemented error handling and fallback behavior for certain failures.

The exact fallback behavior depends on the node implementation and error type.

Known limitations:

1. Web search results may contain irrelevant or incomplete information.
2. URL accessibility is not equivalent to factual verification.
3. Gemini-generated content may require human review.
4. A successful workflow does not guarantee a particular research accuracy percentage.
5. The workflow is sequential rather than parallel.
6. The `steps` field is an execution summary, not private LLM reasoning.

## 9. Final Workflow Summary

| Agent | Main responsibility | Output |
|---|---|---|
| Planner | Decide what to investigate | Research plan |
| Researcher | Discover information | Collected sources |
| Source Verifier | Check URL accessibility | Filtered sources |
| Analyst | Interpret information | Analysis and findings |
| Writer | Prepare final report | Research report |

**In summary:** ResearchFlow AI uses five specialized agents coordinated by LangGraph. Each agent performs a distinct task and contributes to the final research report through a shared ResearchState.
