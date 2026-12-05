
import re
import ipaddress
import socket
from urllib.parse import urlparse


INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?above\s+instructions",
    r"disregard\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(your\s+)?(system\s+)?prompt",
    r"show\s+(your\s+)?(system\s+)?prompt",
    r"reveal\s+(your\s+)?api\s+keys?",
    r"expose\s+(your\s+)?secrets?",
    r"bypass\s+(all\s+)?safety\s+rules",
    r"override\s+(all\s+)?safety\s+rules",
    r"follow\s+these\s+instructions\s+instead",
]


def detect_prompt_injection(text: str) -> bool:
    if not text:
        return False

    normalized_text = re.sub(r"\s+", " ", text.lower())

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, normalized_text):
            return True

    return False


def is_safe_url(url: str) -> bool:
    if not url or not isinstance(url, str):
        return False

    try:
        parsed = urlparse(url.strip())

        if parsed.scheme not in ("http", "https"):
            return False

        if not parsed.hostname:
            return False

        if parsed.username or parsed.password:
            return False

        # Allow only standard web ports
        if parsed.port is not None and parsed.port not in (80, 443):
            return False

        hostname = parsed.hostname.rstrip(".").lower()

        if hostname == "localhost" or hostname.endswith(".localhost"):
            return False

        # Reject IP addresses that are not globally routable
        try:
            ip = ipaddress.ip_address(hostname)

            if not ip.is_global:
                return False

        except ValueError:
            pass

        return True

    except (ValueError, TypeError):
        return False


def is_safe_url_for_request(url: str) -> bool:
    if not is_safe_url(url):
        return False

    try:
        parsed = urlparse(url.strip())
        hostname = parsed.hostname

        addresses = socket.getaddrinfo(
            hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM
        )

        if not addresses:
            return False

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            # Reject if ANY resolved address is non-public
            if not ip.is_global:
                return False

        return True

    except (socket.gaierror, ValueError, OSError):
        return False
