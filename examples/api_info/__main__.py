"""Information about the API: contacts, licence, terms of service and servers.

Run `uv run -m examples.api_info` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import setup_docs

from .constants import INFO, SERVERS
from .handlers import get_version


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_get("/version", get_version, allow_head=False)

    setup_docs(app, info=INFO, servers=SERVERS)

    web.run_app(app)


if __name__ == "__main__":
    main()
