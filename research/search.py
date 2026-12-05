
import requests

from config.config import get_tavily_api_key


TAVILY_URL = "https://api.tavily.com/search"


def search_web(query: str, max_results: int = 5):

    if not query or not query.strip():
        raise ValueError("Research query cannot be empty")

    if not isinstance(max_results, int) or not 1 <= max_results <= 5:
        raise ValueError("max_results must be between 1 and 5")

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
        timeout=30,
        allow_redirects=False
    )

    response.raise_for_status()

    return response.json()
