from research.search import search_web
from research.processor import process_search_results
from research.extractor import extract_webpage

def run_research_agent(task: dict):

    subtopic = task["subtopic"]
    questions = task["research_questions"]

    search_query = f"""
    Research topic: {subtopic}

    Research questions:
    {chr(10).join(questions)}
    """

    search_response = search_web(search_query, max_results=2)
    processed_results = process_search_results(search_response)

    # Extract actual webpage content
    extracted_results = []

    for result in processed_results:

        webpage = extract_webpage(result["url"])

        if webpage:
            # Replace snippet with actual webpage content
            result = {
                **result,
                **webpage
            }

        else:
            # Keep original search result if extraction fails
            result = result

        extracted_results.append(result)

    result = {
        "subtopic": subtopic,
        "findings": extracted_results
    }

    return {
        "research_results": [result]
    }