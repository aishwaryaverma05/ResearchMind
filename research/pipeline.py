from research.graph import research_graph


def run_research(query: str):

    if not query or not query.strip():
        raise ValueError("Research query cannot be empty")

    query = query.strip()

    # Initial state for LangGraph
    initial_state = {
        "query": query,
        "research_plan": {},
        "research_tasks": [],
        "research_results": [],
        "sources": [],
        "final_report": ""
    }

    # Execute the research workflow
    result = research_graph.invoke(initial_state)

    return {
        "query": query,
        "research_plan": result["research_plan"],
        "report": result["final_report"],
        "sources": result["sources"]
    }