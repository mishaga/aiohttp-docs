"""System handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs
from examples.comprehensive.helpers import json_response
from examples.comprehensive.models.system import EchoResponse, Stats


@docs(
    tags=["System"],
    summary="Echo",
    security=[],
    response_models={
        HTTPStatus.OK: EchoResponse,
    },
)
async def echo(request: web.Request) -> web.Response:
    """Return the method of the request, any method is accepted."""
    return json_response(EchoResponse(method=request.method))


async def ping(_: web.Request) -> web.Response:
    """Handlers without `@docs()` don't get into the specification."""
    return web.Response(text="pong")


@docs(
    tags=["Admin"],
    summary="Get statistics",
    security=[{"OAuth2": ["stats:read"]}, {"OpenID": []}],
    response_models={
        HTTPStatus.OK: Stats,
    },
)
async def admin_stats(_: web.Request) -> web.Response:
    """Return statistics."""
    return json_response(Stats(users_count=1, orders_count=2))


@docs(
    tags=["Admin"],
    summary="Purge cache",
    security=[{"OAuth2": ["cache:write"]}],
    response_models={
        HTTPStatus.NO_CONTENT: Response(),  # only a status code, the description is "No Content"
    },
)
async def admin_purge_cache(_: web.Request) -> web.Response:
    """Purge cache with the custom `PURGE` method."""
    return web.Response(status=HTTPStatus.NO_CONTENT)
