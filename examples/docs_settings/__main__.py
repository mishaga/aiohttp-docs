"""Settings of the documentation: URLs, layout, and switching it off in production.

Run `uv run -m examples.docs_settings` and open http://localhost:8080/docs

Run `ENVIRONMENT=PRODUCTION uv run -m examples.docs_settings`, and the same page will return 404 Not Found
"""

import os

from aiohttp import web

from aiohttp_docs import Info, SwaggerLayout, setup_docs

from .handlers import ping


def main() -> None:
    """Run the app."""
    app = web.Application()

    setup_docs(
        app,
        info=Info(title="Docs settings", version="0.1.0"),
        spec_url_path="/docs/openapi.json",
        swagger_url_path="/docs",
        static_url_path="/docs/static",
        layout=SwaggerLayout.STANDALONE,  # with a top bar, where a URL of another specification can be entered
        enabled=os.getenv("ENVIRONMENT") != "PRODUCTION",
    )

    # routes can be added after `setup_docs()`: the specification is built on startup
    app.router.add_get("/ping", ping, allow_head=False)

    web.run_app(app)


if __name__ == "__main__":
    main()
