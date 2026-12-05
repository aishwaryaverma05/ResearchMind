
from research.graph import research_graph
from research.document_processor import process_pdf, retrieve_relevant_chunks
from research.guardrails import detect_prompt_injection


def run_research(query: str, document_path: str = None):

    if not query or not query.strip():
        raise ValueError("Research query cannot be empty")

    query = query.strip()

    # Prompt injection detection
    if detect_prompt_injection(query):
        raise ValueError(
            "Potential prompt injection detected. "
            "Please submit a normal research query."
        )

    document_context = []

    if document_path:
        process_pdf(document_path)
        document_context = retrieve_relevant_chunks(query)

    initial_state = {
        "query": query,
        "research_plan": {},
        "research_tasks": [],
        "research_results": [],
        "sources": [],
        "source_assessments": [],
        "verified_claims": [],
        "final_report": "",
        "document_context": document_context
    }

    result = research_graph.invoke(initial_state)

    return {
        "query": query,
        "research_plan": result["research_plan"],
        "report": result["final_report"],
        "sources": result["sources"],
        "source_assessments": result["source_assessments"],
        "verified_claims": result["verified_claims"]
    }
