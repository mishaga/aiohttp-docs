"""All types of security schemes, except for OAuth2: it is in `examples/oauth2`.

Run `uv run -m examples.security_schemes` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .constants import SECURITY_SCHEMES
from .handlers import show_credentials


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_get("/credentials", show_credentials, allow_head=False)

    setup_docs(
        app,
        info=Info(title="Security schemes", version="0.1.0"),
        security_schemes=SECURITY_SCHEMES,
        security=[{name: []} for name in SECURITY_SCHEMES],  # any of the schemes is enough
    )

    web.run_app(app)


if __name__ == "__main__":
    main()
