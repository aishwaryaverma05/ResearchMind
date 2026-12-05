from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from research.extractor import normalize_url
from research.state import ResearchState
from research.supervisor import research_supervisor
from research.agents import run_research_agent
from research.planner import create_research_plan
from research.llm import generate_research_report

def dispatch_research_tasks(state: ResearchState):

    return [
        Send("research_agent", task)
        for task in state["research_tasks"]
    ]

def generate_research_plan(state: ResearchState):

    plan = create_research_plan(state["query"])

    return {
        "research_plan": plan.model_dump()
    }

def generate_final_report(state: ResearchState):

    query = state["query"]
    research_plan = state["research_plan"]
    research_results = state["research_results"]

    # Step 1: Collect findings from all agents
    all_findings = []

    for result in research_results:
        all_findings.extend(result["findings"])

    # Step 2: Remove duplicate sources
    unique_results = []
    seen_urls = set()

    for finding in all_findings:
        url = finding["url"]
        normalized_url = normalize_url(url)

        if normalized_url and normalized_url not in seen_urls:
            seen_urls.add(normalized_url)
            unique_results.append(finding)

    # Step 3: Limit sources to control token usage
    selected_results = unique_results[:8]

    if not selected_results:
        raise ValueError("No useful search results found")

    # Step 4: Prepare compact research context
    context_parts = []

    for index, result in enumerate(selected_results, start=1):
        context_parts.append(
            f"""
            Source {index}
            Title: {result['title']}
            URL: {result['url']}
            Content: {result['content'][:700]}
            """
        )

    research_context = "\n\n".join(context_parts)

    # Step 5: Prepare complete context
    complete_context = f"""
    RESEARCH PLAN:
    {research_plan}

    RESEARCH FINDINGS:
    {research_context}
    """

    # Step 6: Generate final report
    report = generate_research_report(query, complete_context)

    # Step 7: Preserve selected sources
    sources = [
        {
            "title": result["title"],
            "url": result["url"]
        }
        for result in selected_results
    ]

    return {
        "final_report": report,
        "sources": sources
    }

    

builder = StateGraph(ResearchState)

# Register nodes

builder.add_node("planner", generate_research_plan)
builder.add_node("supervisor", research_supervisor)
builder.add_node("research_agent", run_research_agent)
builder.add_node("report_generator", generate_final_report)

# Define workflow
builder.add_edge(START, "planner")
builder.add_edge("planner", "supervisor")

builder.add_conditional_edges(
    "supervisor",
    dispatch_research_tasks
)

builder.add_edge("research_agent", "report_generator")
builder.add_edge("report_generator", END)

# Compile graph
research_graph = builder.compile()


