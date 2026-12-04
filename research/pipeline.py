
from research.search import search_web
from research.processor import process_search_results
from research.llm import generate_research_report
from research.planner import create_research_plan


def run_research(query: str):

    if not query or not query.strip():
        raise ValueError("Research query cannot be empty")

    query = query.strip()

    # Step 1: Generate research plan
    research_plan = create_research_plan(query)

    # Step 2: Extract subtopics as search queries
    search_queries = [
        subtopic.title
        for subtopic in research_plan.subtopics
    ]

    # Step 3: Search the web
    all_search_results = []

    for search_query in search_queries:

        search_response = search_web(
            search_query,
            max_results=2
        )

        processed_results = process_search_results(
            search_response
        )

        all_search_results.extend(processed_results)

    if not all_search_results:
        raise ValueError("No useful search results found")

    # Step 4: Remove duplicate sources
    unique_results = []
    seen_urls = set()

    for result in all_search_results:

        url = result["url"]

        if url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(result)

    # Step 5: Limit sources to control token usage
    selected_results = unique_results[:8]

    # Step 6: Prepare compact research context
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

    # Step 7: Prepare research plan context
    plan_context = research_plan.model_dump_json(indent=2)

    complete_context = f"""
    RESEARCH PLAN:
    {plan_context}

    WEB RESEARCH FINDINGS:
    {research_context}
    """

    # Step 8: Generate research report
    report = generate_research_report(
        query,
        complete_context
    )

    # Step 9: Preserve original sources
    sources = [
        {
            "title": result["title"],
            "url": result["url"]
        }
        for result in selected_results
    ]

    return {
        "query": query,
        "research_plan": research_plan.model_dump(),
        "report": report,
        "sources": sources
    }
