"""Components: responses, request bodies, parameters, headers and examples which are used by several endpoints.

Run `uv run -m examples.reusable_components` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .constants import COMPONENTS
from .handlers import create_book, get_book, list_books, update_book


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_get("/books", list_books, allow_head=False)
    app.router.add_post("/books", create_book)
    app.router.add_get("/books/{book_id}", get_book, allow_head=False)
    app.router.add_put("/books/{book_id}", update_book)

    setup_docs(app, info=Info(title="Reusable components", version="0.1.0"), components=COMPONENTS)

    web.run_app(app)


if __name__ == "__main__":
    main()
