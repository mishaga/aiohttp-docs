"""Class-based view: every method of it is documented separately.

Run `uv run -m examples.class_based_views` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .views import ItemView


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_view("/items/{item_id}", ItemView)

    setup_docs(app, info=Info(title="Class-based views", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
