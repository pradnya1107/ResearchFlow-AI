
import os
import re
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv
from ddgs import DDGS
from langchain_google_genai import ChatGoogleGenerativeAI


# Load environment variables
load_dotenv(override=True)


# --------------------------------------------------
# 1. GEMINI CONFIGURATION
# --------------------------------------------------

def get_llm():
    api_key = (
        os.getenv("GOOGLE_API_KEY")
        or os.getenv("GEMINI_API_KEY")
        or ""
    ).strip()

    if not api_key:
        print("Gemini API key is missing.")
        return None

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    print("Gemini model selected:", model_name)

    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0.2,
        timeout=60,
        max_retries=1,
    )


# --------------------------------------------------
# 2. COMMON AI FUNCTION
# --------------------------------------------------

def ask_ai(prompt):
    llm = get_llm()

    if not llm:
        return None

    try:
        response = llm.invoke(prompt)
        content = response.content

        if isinstance(content, str):
            return content.strip()

        if isinstance(content, list):
            text_parts = []

            for block in content:
                if isinstance(block, dict):
                    if block.get("type") == "text":
                        text_parts.append(block.get("text", ""))

                elif hasattr(block, "text"):
                    text_parts.append(block.text)

            return "\n".join(text_parts).strip()

        return str(content)

    except Exception as error:
        print("Gemini error:", error)
        return None


# --------------------------------------------------
# 3. PLANNER AGENT
# --------------------------------------------------

def planner(state):
    print("\nPlanner Agent started...")

    topic = state.get("topic", "")

    prompt = f"""
    You are a professional research planning agent.

    Create a structured research plan for this topic:

    {topic}

    Requirements:
    - Provide 5 to 7 research steps.
    - Cover important concepts and challenges.
    - Include risks, evidence and practical examples.
    - Keep each step clear and concise.
    - Return only the numbered research plan.
    """

    response = ask_ai(prompt)

    if response:
        plan = [
            line.strip()
            for line in response.splitlines()
            if line.strip()
        ]
    else:
        plan = [
            f"Understand the fundamentals of {topic}",
            f"Identify important challenges in {topic}",
            f"Explore risks and possible solutions",
            f"Find research papers and reliable sources",
            f"Analyze evidence and practical applications",
            f"Prepare the final research report"
        ]

    print("Research plan created.")

    return {
        "plan": plan,
        "steps": state.get("steps", [])
        + ["Planner Agent: research plan created"]
    }


# --------------------------------------------------
# 4. RESEARCHER AGENT
# --------------------------------------------------

def researcher(state):
    print("\nResearcher Agent started...")

    topic = state.get("topic", "").strip()
    plan = state.get("plan", [])
    sources = []
    seen_urls = set()
    blocked_terms = [
        "porn", "xxx", "casino", "gambling",
        "adult games", "online betting"
    ]

    plan_focus = ""
    if isinstance(plan, list) and plan:
        first_step = re.sub(r"^\d+[\).\s-]+", "", str(plan[0])).strip()
        plan_focus = first_step[:80]

    second_query = (
        f"{topic} {plan_focus}".strip()
        if plan_focus
        else f"{topic} overview applications and evidence"
    )

    queries = [
        f"{topic} research and latest information",
        second_query,
        f"{topic} challenges risks and case studies"
    ]

    try:
        with DDGS() as ddgs:

            for query in queries:
                results = ddgs.text(
                    query,
                    max_results=8
                ) or []

                for result in results:
                    url = result.get("href", "").strip()
                    title = result.get("title", "").strip()
                    body = result.get("body", "").strip()

                    if not url.startswith("https://"):
                        continue

                    if not title or url in seen_urls:
                        continue

                    combined_text = (
                        title + " " + body + " " + url
                    ).lower()

                    if any(
                        term in combined_text
                        for term in blocked_terms
                    ):
                        continue

                    domain = urlparse(url).netloc.lower()

                    if not domain:
                        continue

                    seen_urls.add(url)

                    source = (
                        f"Title: {title}\n"
                        f"URL: {url}\n"
                        f"Summary: {body}"
                    )

                    sources.append(source)

                    if len(sources) >= 8:
                        break

                if len(sources) >= 8:
                    break

    except Exception as error:
        print("Research search error:", error)

    print(f"Researcher found {len(sources)} sources.")

    return {
        "sources": sources,
        "steps": state.get("steps", [])
        + ["Researcher Agent: source search completed"]
    }


# --------------------------------------------------
# 5. SOURCE VERIFICATION AGENT
# --------------------------------------------------

def source_verifier(state):
    print("\nSource Verification Agent started...")

    sources = state.get("sources", [])
    verified_sources = []
    seen_urls = set()

    for source in sources:

        match = re.search(
            r"https?://[^\s]+",
            source
        )

        if not match:
            continue

        url = match.group(0).rstrip(".,);]")

        if url in seen_urls:
            continue

        seen_urls.add(url)

        try:
            response = requests.get(
                url,
                timeout=8,
                allow_redirects=True,
                headers={
                    "User-Agent": "Mozilla/5.0 ResearchFlowAI/1.0"
                }
            )

            if response.status_code == 200:
                verified_sources.append(source)
                print(f"Accessible: {url}")

            else:
                print(
                    f"Unavailable ({response.status_code}): {url}"
                )

        except requests.RequestException as error:
            print(f"Could not access {url}: {error}")

    print(
        f"Source verification completed: "
        f"{len(verified_sources)}/{len(sources)} accessible"
    )

    return {
        "sources": verified_sources,
        "steps": state.get("steps", [])
        + ["Source Verification Agent: URL accessibility checked"]
    }


# --------------------------------------------------
# 6. ANALYST AGENT
# --------------------------------------------------

def analyst(state):
    print("\nAnalyst Agent started...")

    topic = state.get("topic", "")
    plan = state.get("plan", [])
    sources = state.get("sources", [])

    plan_text = "\n".join(plan) if plan else "No plan provided."
    source_text = (
        "\n\n".join(sources)
        if sources
        else "No verified external sources were retrieved."
    )

    prompt = f"""
    You are a professional research analyst.

    Research Topic:
    {topic}

    Research Plan:
    {plan_text}

    Available Sources:
    {source_text}

    Analyze the available source summaries.

    Requirements:
    1. Identify important findings.
    2. Explain major risks and challenges.
    3. Compare relevant points from the sources.
    4. Identify practical solutions.
    5. Mention evidence gaps and limitations.
    6. Do not invent statistics, facts or citations.
    7. Use only the information provided.

    Write a structured research analysis.
    """

    response = ask_ai(prompt)

    if response:
        analysis = response
    else:
        analysis = (
            "AI analysis could not be generated. "
            "Please check the Gemini API configuration. "
            f"Available source count: {len(sources)}"
        )

    print("Analysis completed.")

    return {
        "analysis": analysis,
        "findings": analysis,
        "steps": state.get("steps", [])
        + ["Analyst Agent: evidence analysis completed"]
    }


# --------------------------------------------------
# 7. WRITER AGENT
# --------------------------------------------------

def writer(state):
    print("\nWriter Agent started...")

    topic = state.get("topic", "")
    plan = state.get("plan", [])
    sources = state.get("sources", [])
    analysis = state.get("analysis", "")

    plan_text = "\n".join(plan) if plan else "No plan provided."
    source_text = (
        "\n\n".join(sources)
        if sources
        else "No verified external sources were available."
    )

    prompt = f"""
    You are a professional research report writer.

    Create a detailed and professional research report.

    Topic:
    {topic}

    Research Plan:
    {plan_text}

    Analysis:
    {analysis}

    Sources:
    {source_text}

    Use the following structure:

    1. Title
    2. Executive Summary
    3. Introduction
    4. Research Objectives
    5. Research Methodology
    6. Key Findings
    7. Detailed Analysis
    8. Risks and Challenges
    9. Recommendations
    10. Conclusion
    11. References

    Requirements:
    - Use clear professional language.
    - Keep the report well structured.
    - Use only supported information.
    - Do not invent facts or statistics.
    - Include source URLs from the provided sources.
    - Mention limitations when evidence is insufficient.
    """

    response = ask_ai(prompt)

    if response:
        report = response
    else:
        report = f"""
# Research Report: {topic}

## Executive Summary

An automated research report for {topic}.

## Research Plan

{chr(10).join(plan)}

## Analysis

{analysis}

## References

{source_text}

## Conclusion

Gemini report generation was unavailable.
Please check the API configuration and try again.
"""

    print("Final research report prepared.")

    return {
        "report": report,
        "steps": state.get("steps", [])
        + ["Writer Agent: final report prepared"]
    }
