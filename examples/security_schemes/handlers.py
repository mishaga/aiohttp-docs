"""Request handlers."""

from http import HTTPStatus

from aiohttp import hdrs, web

from aiohttp_docs import docs

from .models import Credentials


@docs(summary="Show credentials", response_models={HTTPStatus.OK: Credentials})
async def show_credentials(request: web.Request) -> web.Response:
    """Return received credentials: click "Authorize" in Swagger UI, and see what it sends."""
    credentials = Credentials(
        authorization=request.headers.get(hdrs.AUTHORIZATION),
        api_key_header=request.headers.get("X-Api-Key"),
        api_key_query=request.query.get("api_key"),
        api_key_cookie=request.cookies.get("session_id"),
    )
    return web.json_response(text=credentials.model_dump_json())
