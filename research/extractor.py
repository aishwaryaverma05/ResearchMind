
import requests
import re

from bs4 import BeautifulSoup
from urllib.parse import (
    urlparse,
    urlunparse,
    parse_qsl,
    urlencode
)

from research.guardrails import (
    is_safe_url,
    is_safe_url_for_request
)


MAX_RESPONSE_SIZE = 2 * 1024 * 1024


def fetch_webpage(url: str):

    # Validate URL format
    if not is_safe_url(url):
        return None

    # Validate DNS resolution
    if not is_safe_url_for_request(url):
        return None

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; ResearchMind/1.0)"
    }

    try:
        with requests.get(
            url,
            headers=headers,
            timeout=10,
            allow_redirects=False,
            stream=True
        ) as response:

            # Reject redirects
            if response.is_redirect or response.is_permanent_redirect:
                return None

            response.raise_for_status()

            # Allow only HTML content
            content_type = response.headers.get("Content-Type", "")

            if "text/html" not in content_type.lower():
                return None

            # Check declared response size
            content_length = response.headers.get("Content-Length")

            if content_length:
                if int(content_length) > MAX_RESPONSE_SIZE:
                    return None

            # Read limited response data
            html = response.raw.read(
                MAX_RESPONSE_SIZE + 1,
                decode_content=True
            )

            if len(html) > MAX_RESPONSE_SIZE:
                return None

            encoding = response.encoding or "utf-8"

            return html.decode(encoding, errors="replace")

    except (
        requests.RequestException,
        ValueError,
        OSError
    ):
        return None


def extract_webpage_content(html: str):

    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")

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

    title = ""

    if soup.title:
        title = soup.title.get_text(strip=True)

    content = soup.get_text(separator=" ", strip=True)
    content = re.sub(r"\s+", " ", content).strip()
    content = content[:5000]

    return {
        "title": title,
        "content": content
    }


def normalize_url(url: str):

    if not url:
        return None

    parsed_url = urlparse(url)

    domain = parsed_url.netloc.lower()

    if domain.startswith("www."):
        domain = domain[4:]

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

    path = parsed_url.path.rstrip("/") or "/"

    return urlunparse((
        parsed_url.scheme.lower(),
        domain,
        path,
        "",
        urlencode(query_params),
        ""
    ))


def extract_metadata(url: str, title: str):

    parsed_url = urlparse(url)

    return {
        "url": url,
        "domain": parsed_url.netloc,
        "title": title
    }


def extract_webpage(url: str):

    html = fetch_webpage(url)

    if not html:
        return None

    extracted_data = extract_webpage_content(html)

    if not extracted_data or not extracted_data["content"]:
        return None

    metadata = extract_metadata(
        url,
        extracted_data["title"]
    )

    return {
        **metadata,
        "content": extracted_data["content"]
    }
