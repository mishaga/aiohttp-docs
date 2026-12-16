"""All ways to describe responses: with or without a model, a description, and a standard status code.

Run `uv run -m examples.responses` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import delete_report, get_report


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_get("/report", get_report, allow_head=False)
    app.router.add_delete("/report", delete_report)

    setup_docs(app, info=Info(title="Responses", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
