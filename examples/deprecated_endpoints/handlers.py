"""Request handlers."""

from http import HTTPStatus
from warnings import deprecated

from aiohttp import web

from aiohttp_docs import docs

from .models import Status


@docs(
    tags=["Status"],
    summary="Get status (v1)",
    deprecated=True,  # only for the documentation
    response_models={HTTPStatus.OK: Status},
)
async def status_v1(_: web.Request) -> web.Response:
    """Use `GET /v3/status` instead."""
    return web.json_response({"status": "ok"})


@deprecated("Use status_v3 instead")  # the function itself is deprecated, and the documentation reflects it
@docs(
    tags=["Status"],
    summary="Get status (v2)",
    response_models={HTTPStatus.OK: Status},
)
async def status_v2(_: web.Request) -> web.Response:
    """Use `GET /v3/status` instead."""
    return web.json_response({"status": "ok"})


@docs(
    tags=["Status"],
    summary="Get status",
    response_models={HTTPStatus.OK: Status},
)
async def status_v3(_: web.Request) -> web.Response:
    """Return status."""
    return web.json_response({"status": "ok"})
