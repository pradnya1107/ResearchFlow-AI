
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from duckduckgo_search import DDGS

load_dotenv()


def get_llm():
    key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not key:
        return None

    return ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        google_api_key=key,
        temperature=0.2
    )


def ask_ai(prompt):
    llm = get_llm()
    if not llm:
        return None

    try:
        return llm.invoke(prompt).content
    except Exception as e:
        print("Gemini fallback:", e)
        return None


def planner(state):
    topic = state["topic"]

    prompt = f"""
    Create a short research plan for: {topic}
    Give 4 clear research steps.
    """

    result = ask_ai(prompt)

    plan = (
        [line.strip("- ") for line in result.splitlines() if line.strip()]
        if result else [
            f"Understand the topic: {topic}",
            "Identify benefits and opportunities",
            "Identify risks and challenges",
            "Prepare evidence-based conclusions"
        ]
    )

    return {
        "plan": plan,
        "steps": state["steps"] + ["Planner Agent: Research plan created"]
    }


def researcher(state):
    topic = state["topic"]
    sources = []

    try:
        results = DDGS().text(topic, max_results=5)
        for item in results:
            title = item.get("title", "")
            body = item.get("body", "")
            url = item.get("href", "")
            sources.append(f"{title}\n{body}\nSource: {url}")
    except Exception as e:
        print("Search fallback:", e)

    if not sources:
        sources = [
            "DEMO DATA: Research search is unavailable. "
            "This is illustrative information, not verified live evidence. "
            "Use a connected search service for real sources."
        ]

    findings = "\n\n".join(sources)

    return {
        "sources": sources,
        "findings": findings,
        "steps": state["steps"] + [
            "Research Agent: Search attempted; findings collected or fallback used"
        ]
    }


def analyst(state):
    prompt = f"""
    Analyze this research topic: {state['topic']}

    Research information:
    {state['findings']}

    Provide:
    1. Main insights
    2. Benefits
    3. Risks
    4. Limitations
    """

    result = ask_ai(prompt)

    if not result:
        result = (
            f"Analysis of {state['topic']}:\n"
            "The available findings should be assessed for relevance, "
            "reliability, benefits, risks and limitations. "
            "The current demo fallback does not establish verified facts."
        )

    return {
        "analysis": result,
        "steps": state["steps"] + ["Analyst Agent: Findings analyzed"]
    }


def writer(state):
    prompt = f"""
    Write a structured research report.

    Topic: {state['topic']}
    Plan: {state['plan']}
    Findings: {state['findings']}
    Analysis: {state['analysis']}

    Include introduction, key findings, analysis and conclusion.
    Clearly distinguish verified evidence from missing information.
    """

    result = ask_ai(prompt)

    if not result:
        result = f"""
# Research Report: {state['topic']}

## 1. Introduction
This report demonstrates a multi-agent research workflow.

## 2. Research Plan
{chr(10).join('- ' + x for x in state['plan'])}

## 3. Findings
{state['findings']}

## 4. Analysis
{state['analysis']}

## 5. Conclusion
Further verification using reliable sources is recommended.
This report uses demo fallback content where live research or AI
generation was unavailable.
"""

    return {
        "report": result,
        "steps": state["steps"] + ["Writer Agent: Final report generated"]
    }
