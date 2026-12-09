
from typing import TypedDict, List


class ResearchState(TypedDict):
    topic: str
    plan: List[str]
    sources: List[str]
    findings: str
    analysis: str
    report: str
    steps: List[str]
