"""Views which take and return Pydantic models, `TypedView` parses requests and documents methods by annotations.

Run `uv run -m examples.typed_view` and open http://localhost:8080/api/docs
"""

from aiohttp import web

from aiohttp_docs import Info, setup_docs

from .views import UsersView, UserView


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_view("/users", UsersView)
    app.router.add_view("/users/{user_id}", UserView)

    setup_docs(app, info=Info(title="Typed view", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
