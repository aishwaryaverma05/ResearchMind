from typing import TypedDict, Annotated
import operator

class ResearchState(TypedDict):

    query: str
    research_plan: dict
    research_tasks: list
    research_results: Annotated[list, operator.add]
    sources: list
    final_report: str
    source_assessments: list
    verified_claims: list   
    document_context: list