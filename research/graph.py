import json
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from research.extractor import normalize_url
from research.state import ResearchState
from research.supervisor import research_supervisor
from research.agents import run_research_agent
from research.planner import create_research_plan
from research.llm import generate_research_report
from research.evidence import (
    evaluate_source_credibility,
    extract_claims,
    verify_claims
)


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
    document_context = state.get("document_context", [])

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

    # Assign unique IDs to sources
    for index, result in enumerate(unique_results, start=1):
        result["source_id"] = f"Source {index}"

    # Step 3: Limit sources to control token usage
    selected_results = unique_results[:5]

    if not selected_results and not document_context:
        raise ValueError("No useful web or document sources found")


    # Step 4: Prepare web research data
    web_sources = []

    for result in selected_results:
        web_sources.append({
            "source_id": result["source_id"],
            "title": result["title"],
            "url": result["url"],
            "content": result["content"][:450]
        })

    # Step 5: Prepare uploaded document data
    document_chunks = []

    for index, item in enumerate(document_context[:3], start=1):
        document_chunks.append({
            "chunk_id": index,
            "content": item["text"][:700]
        })

    # Step 6: Serialize research context as data
    research_data = {
        "research_plan": research_plan,
        "web_sources": web_sources,
        "uploaded_document_chunks": document_chunks
    }

    complete_context = json.dumps(
        research_data,
        ensure_ascii=False,
        indent=2
    )


    # Step 7: Generate final report
    report = generate_research_report(query, complete_context)

    # Step 8: Evaluate web source credibility
    source_assessments = [
        evaluate_source_credibility(source)
        for source in selected_results
    ]

    # Step 9: Extract factual claims
    claims = extract_claims(report)

    # Step 10: Verify claims against web sources
    verified_claims = verify_claims(
        claims,
        selected_results,
        document_context
    ) if selected_results or document_context else []

    # Step 11: Preserve selected web sources
    sources = [
        {
            "source_id": result["source_id"],
            "title": result["title"],
            "url": result["url"],
            "content": result["content"]
        }
        for result in selected_results
    ]

    return {
        "final_report": report,
        "sources": sources,
        "source_assessments": [
            assessment.model_dump()
            for assessment in source_assessments
        ],
        "verified_claims": [
            claim.model_dump()
            for claim in verified_claims
        ]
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
