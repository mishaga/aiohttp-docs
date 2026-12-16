"""Links: how to use a response of one operation in a request to another one.

Run `uv run -m examples.links` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .handlers import create_user, get_user, list_user_orders


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_post("/users", create_user)
    app.router.add_get("/users/{user_id}", get_user, allow_head=False)
    app.router.add_get("/users/{user_id}/orders", list_user_orders, allow_head=False)

    setup_docs(app, info=Info(title="Links", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
