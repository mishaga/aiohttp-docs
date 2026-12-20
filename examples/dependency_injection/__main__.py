"""`InjectableTypedView`: `TypedView` which receives its dependencies from aiohttp-di.

It requires the `di` extra: `pip install aiohttp-docs[di]`.
Run `uv run -m examples.dependency_injection` and open http://localhost:8080/api/docs
"""

from aiohttp import web
from aiohttp_di import provide, validate_views

from aiohttp_docs import Info, setup_docs

from .repository import UsersRepository
from .views import UsersView, UserView


def main() -> None:
    """Run the app."""
    app = web.Application()
    app.router.add_view("/users", UsersView)
    app.router.add_view("/users/{user_id}", UserView)

    provide(app, UsersRepository, factory=UsersRepository)
    validate_views(app)  # checks that all dependencies of the views are provided

    setup_docs(app, info=Info(title="Dependency injection", version="0.1.0"))

    web.run_app(app)


if __name__ == "__main__":
    main()
