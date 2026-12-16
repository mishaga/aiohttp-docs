"""Callbacks and webhooks: requests which the server sends to its clients.

A callback is a result of a request to the API, and a client gives a URL for it in this request.
A webhook is sent on its own, and its URL is configured somewhere else, e.g. in a personal account.
The global security is applied to both of them, unless they have their own one.

Run `uv run -m examples.callbacks_and_webhooks` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .constants import SECURITY, SECURITY_SCHEMES, WEBHOOKS
from .handlers import create_report


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_post("/reports", create_report)

    setup_docs(
        app,
        info=Info(title="Callbacks and webhooks", version="0.1.0"),
        security_schemes=SECURITY_SCHEMES,
        security=SECURITY,
        webhooks=WEBHOOKS,
    )

    web.run_app(app)


if __name__ == "__main__":
    main()
