import re

# Places of the page with addresses: links, scripts, the specification and the page of OAuth2
REFERENCE_PATTERN = r'(?:href=|src=|url: |new URL\()"([^"]+)"'


def get_page_references(html: str) -> list[str]:
    """Return all addresses which a browser requests to show the page with Swagger UI."""
    return re.findall(REFERENCE_PATTERN, html)
