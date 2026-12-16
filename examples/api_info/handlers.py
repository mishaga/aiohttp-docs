"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .constants import INFO
from .models import Version


@docs(summary="Get API version", response_models={HTTPStatus.OK: Version})
async def get_version(_: web.Request) -> web.Response:
    """Return the version of the API."""
    return web.json_response(text=Version(version=INFO.version).model_dump_json())
