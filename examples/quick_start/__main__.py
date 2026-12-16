"""Minimal app: one documented endpoint.

Run `uv run -m examples.quick_start` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import not_documented, users_me


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_get("/users/me", users_me, allow_head=False)
    app.router.add_get("/ping", not_documented)

    setup_docs(app, info=Info(title="Quick start", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
