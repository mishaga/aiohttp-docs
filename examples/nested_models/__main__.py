"""Nested, recursive and root models.

All models are added to `components/schemas`, including the ones which are used only inside other models.

Run `uv run -m examples.nested_models` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import get_category_tree, get_order, update_tags


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.add_routes(
        [
            web.get("/order", get_order, allow_head=False),
            web.get("/categories", get_category_tree, allow_head=False),
            web.put("/tags", update_tags),
        ],
    )

    setup_docs(app, info=Info(title="Nested models", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
