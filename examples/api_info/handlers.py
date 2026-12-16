"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import ExternalDocumentation, docs

from .constants import INFO
from .models import Version


@docs(
    tags=["Version"],
    summary="Get API version",
    external_docs=ExternalDocumentation(url="https://example.com/versioning", description="How versions are changed"),
    response_models={HTTPStatus.OK: Version},
)
async def get_version(_: web.Request) -> web.Response:
    """Return the version of the API."""
    return web.json_response(text=Version(version=INFO.version).model_dump_json())
