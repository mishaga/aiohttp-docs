"""Header and cookie parameters.

Run `uv run -m examples.headers_and_cookies` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import get_settings


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_get("/settings", get_settings, allow_head=False)

    setup_docs(app, info=Info(title="Headers and cookies", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
