"""Generic models: one `Page` for lists of different objects.

Run `uv run -m examples.generic_models` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import list_books, list_users


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_get("/users", list_users, allow_head=False)
    app.router.add_get("/books", list_books, allow_head=False)

    setup_docs(app, info=Info(title="Generic models", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
