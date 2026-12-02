def process_search_results(search_response: dict):
    """
    Extract and clean useful information from Tavily results.
    """

    if not isinstance(search_response, dict):
        raise ValueError("Invalid search response")

    results = search_response.get("results", [])

    if not isinstance(results, list):
        raise ValueError("Invalid results format")

    processed_results = []

    for result in results:

        title = result.get("title", "").strip()
        url = result.get("url", "").strip()
        content = result.get("content", "").strip()

        if not content or not url:
            continue

        processed_results.append({
            "title": title,
            "url": url,
            "content": content[:1500],
            "score": result.get("score")
        })

    return processed_results