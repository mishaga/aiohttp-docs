"""Path and query parameters: aliases, defaults, enums, examples, deprecated and hidden parameters.

Run `uv run -m examples.path_and_query_parameters` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import list_orders


def main() -> None:
    """Run the app."""
    app = web.Application()
    # the regular expression is not shown in the documentation, the path there is `/users/{user_id}/orders`
    app.router.add_get(r"/users/{user_id:\d+}/orders", list_orders, allow_head=False)

    setup_docs(app, info=Info(title="Path and query parameters", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
