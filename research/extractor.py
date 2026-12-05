
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode
import re


def fetch_webpage(url: str):

    # Step 1: Validate URL
    parsed_url = urlparse(url)

    if parsed_url.scheme not in ["http", "https"]:
        return None

    if not parsed_url.hostname:
        return None

    # Step 2: Set request headers
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; ResearchMind/1.0)"
    }

    try:
        # Step 3: Fetch webpage
        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        response.raise_for_status()

        # Step 4: Check content type
        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            return None

        return response.text

    except requests.RequestException:
        return None


def extract_webpage_content(html: str):

    if not html:
        return None

    # Step 1: Parse HTML
    soup = BeautifulSoup(html, "html.parser")

    # Step 2: Remove unnecessary HTML elements
    unwanted_tags = [
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "aside",
        "form",
        "noscript"
    ]

    for tag in soup.find_all(unwanted_tags):
        tag.decompose()

    # Step 3: Extract page title
    title = ""

    if soup.title:
        title = soup.title.get_text(strip=True)

    # Step 4: Extract readable text
    content = soup.get_text(separator=" ", strip=True)
    # Clean unnecessary whitespace
    content = re.sub(r"\s+", " ", content).strip()

    # Limit extracted content
    content = content[:5000]

    return {
        "title": title,
        "content": content
    }

def normalize_url(url: str):  # duplicate url se bacahne ke liye

    if not url:
        return None

    parsed_url = urlparse(url)

    # Remove www. from domain
    domain = parsed_url.netloc.lower()

    if domain.startswith("www."):
        domain = domain[4:]

    # Remove tracking parameters
    tracking_params = [
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "fbclid",
        "gclid"
    ]

    query_params = [
        (key, value)
        for key, value in parse_qsl(parsed_url.query)
        if key.lower() not in tracking_params
    ]

    # Remove trailing slash
    path = parsed_url.path.rstrip("/") or "/"

    normalized_url = urlunparse((
        parsed_url.scheme.lower(),
        domain,
        path,
        "",
        urlencode(query_params),
        ""
    ))

    return normalized_url

def extract_metadata(url: str, title: str):

    parsed_url = urlparse(url)

    return {
        "url": url,
        "domain": parsed_url.netloc,
        "title": title
    }



def extract_webpage(url: str):

    # Step 1: Fetch raw HTML
    html = fetch_webpage(url)

    if not html:
        return None

    # Step 2: Extract readable content
    extracted_data = extract_webpage_content(html)

    if not extracted_data or not extracted_data["content"]:
        return None

    # Step 3: Extract metadata
    metadata = extract_metadata(
        url,
        extracted_data["title"]
    )

    # Step 4: Combine metadata and content
    return {
        **metadata,
        "content": extracted_data["content"]
    }
