import requests

from config.config import get_tavily_api_key


TAVILY_URL = "https://api.tavily.com/search"


def search_web(query: str, max_results: int = 5):

    if not query or not query.strip():
        raise ValueError("Research query cannot be empty")

    headers = {
        "Authorization": f"Bearer {get_tavily_api_key()}",
        "Content-Type": "application/json"
    }

    payload = {
        "query": query,
        "max_results": max_results,
        "search_depth": "basic"
    }

    response = requests.post(
        TAVILY_URL,
        headers=headers,
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    return response.json()