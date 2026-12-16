"""Two ways to mark an endpoint as deprecated, and a deprecated field.

Run `uv run -m examples.deprecated_endpoints` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import status_v1, status_v2, status_v3


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.add_routes(
        [
            web.get("/v1/status", status_v1, allow_head=False),
            web.get("/v2/status", status_v2, allow_head=False),
            web.get("/v3/status", status_v3, allow_head=False),
        ],
    )

    setup_docs(app, info=Info(title="Deprecated endpoints", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
