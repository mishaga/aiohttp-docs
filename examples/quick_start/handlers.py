"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .models import User


@docs(
    tags=["Users"],
    summary="Get current user",
    response_models={HTTPStatus.OK: User},
)
async def users_me(_: web.Request) -> web.Response:
    """Return the current user.

    The docstring becomes a description of the endpoint, unless `description` is passed to `@docs()`.
    """
    user = User(id=1, name="John")
    return web.json_response(text=user.model_dump_json())


async def not_documented(_: web.Request) -> web.Response:
    """Handlers without `@docs()` don't get into the specification."""
    return web.Response(text="pong")
