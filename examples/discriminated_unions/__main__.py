"""Discriminated unions: the schema of an object depends on the value of one of its fields.

Run `uv run -m examples.discriminated_unions` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import create_payment


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_post("/payments", create_payment)

    setup_docs(app, info=Info(title="Discriminated unions", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
