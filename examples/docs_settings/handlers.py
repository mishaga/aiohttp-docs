"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .models import Pong


@docs(
    summary="Ping",
    description="`description` is used instead of the docstring",
    response_models={HTTPStatus.OK: Pong},
)
async def ping(_: web.Request) -> web.Response:
    """Return pong, this docstring is not shown in the documentation."""
    return web.json_response(text=Pong(message="pong").model_dump_json())
