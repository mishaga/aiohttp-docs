"""HTTP methods: `QUERY`, custom ones, and all methods at once.

`QUERY` and custom methods (`additionalOperations`) are new in OpenAPI 3.2.

Run `uv run -m examples.http_methods` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import echo, patch_cache, purge_cache, search


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.add_routes(
        [
            web.patch("/cache", patch_cache),
            web.route("PURGE", "/cache", purge_cache),  # custom methods go to `additionalOperations`
            web.route("QUERY", "/search", search),  # like GET, but with a body
            web.route("*", "/echo", echo),  # is shown as a separate operation for every method
        ],
    )

    setup_docs(app, info=Info(title="HTTP methods", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
