"""Request handlers.

The library only describes security, so check authorization in your handlers or middlewares.
"""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .models import Status


@docs(summary="Global security", response_models={HTTPStatus.OK: Status})
async def global_security(_: web.Request) -> web.Response:
    """`security` is not passed, so the one from `setup_docs()` is applied."""
    return web.json_response({"status": "ok"})


@docs(summary="Public endpoint", security=[], response_models={HTTPStatus.OK: Status})
async def public(_: web.Request) -> web.Response:
    """Authorization is not required."""
    return web.json_response({"status": "ok"})


@docs(
    summary="Any of the schemes",
    security=[{"Bearer": []}, {"ApiKey": []}],
    response_models={HTTPStatus.OK: Status},
)
async def any_scheme(_: web.Request) -> web.Response:
    """A token or an API key is required."""
    return web.json_response({"status": "ok"})


@docs(
    summary="Both schemes",
    security=[{"Bearer": [], "ApiKey": []}],
    response_models={HTTPStatus.OK: Status},
)
async def both_schemes(_: web.Request) -> web.Response:
    """A token and an API key are required."""
    return web.json_response({"status": "ok"})


@docs(
    summary="Optional authorization",
    security=[{}, {"Bearer": []}],
    response_models={HTTPStatus.OK: Status},
)
async def optional(_: web.Request) -> web.Response:
    """Works without authorization, but accepts a token."""
    return web.json_response({"status": "ok"})
