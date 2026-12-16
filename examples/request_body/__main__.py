"""JSON request body: constraints, default values and examples of fields.

Run `uv run -m examples.request_body` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import create_user


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_post("/users", create_user)

    setup_docs(app, info=Info(title="Request body", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
