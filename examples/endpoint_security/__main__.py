"""Security of individual endpoints: they can override the global one.

Run `uv run -m examples.endpoint_security` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .constants import SECURITY_SCHEMES
from .handlers import any_scheme, both_schemes, global_security, optional, public


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.add_routes(
        [
            web.get("/global", global_security, allow_head=False),
            web.get("/public", public, allow_head=False),
            web.get("/any", any_scheme, allow_head=False),
            web.get("/both", both_schemes, allow_head=False),
            web.get("/optional", optional, allow_head=False),
        ],
    )

    setup_docs(
        app,
        info=Info(title="Endpoint security", version="0.1.0"),
        security_schemes=SECURITY_SCHEMES,
        security=[{"Bearer": []}],  # for all endpoints without their own `security`
    )

    web.run_app(app)


if __name__ == "__main__":
    main()
