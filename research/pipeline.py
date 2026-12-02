from research.search import search_web
from research.processor import process_search_results
from research.llm import generate_research_report


def run_research(query: str):

    if not query or not query.strip():
        raise ValueError("Research query cannot be empty")

    # Step 1: Search the web
    search_response = search_web(query)

    # Step 2: Process search results
    processed_results = process_search_results(search_response)

    if not processed_results:
        raise ValueError("No useful search results found")

    # Step 3: Prepare research context
    context_parts = []

    for index, result in enumerate(processed_results, start=1):

        context_parts.append(
            f"""
            Source {index}
            Title: {result['title']}
            URL: {result['url']}
            Content: {result['content']}
            """
        )

    research_context = "\n\n".join(context_parts)

    # Step 4: Generate research report
    report = generate_research_report(
        query,
        research_context
    )

    # Step 5: Preserve original sources
    sources = [
        {
            "title": result["title"],
            "url": result["url"]
        }
        for result in processed_results
    ]

    return {
        "query": query,
        "report": report,
        "sources": sources
    }