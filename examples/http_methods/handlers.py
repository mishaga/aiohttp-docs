"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs

from .models import CacheSettings, EchoResponse, SearchRequest, SearchResponse


@docs(
    tags=["Cache"],
    summary="Change cache settings",
    body_model=CacheSettings,
    response_models={HTTPStatus.OK: CacheSettings},
)
async def patch_cache(request: web.Request) -> web.Response:
    """Change cache settings."""
    settings = CacheSettings.model_validate_json(await request.read())
    return web.json_response(text=settings.model_dump_json())


@docs(
    tags=["Cache"],
    summary="Purge cache",
    response_models={HTTPStatus.NO_CONTENT: Response(description="Cache is empty")},
)
async def purge_cache(_: web.Request) -> web.Response:
    """Purge cache."""
    return web.Response(status=HTTPStatus.NO_CONTENT)


@docs(
    tags=["Search"],
    summary="Search",
    body_model=SearchRequest,
    response_models={HTTPStatus.OK: SearchResponse},
)
async def search(request: web.Request) -> web.Response:
    """Search with a complex filter, which doesn't fit into a query string."""
    body = SearchRequest.model_validate_json(await request.read())
    return web.json_response(text=SearchResponse(found=body.words).model_dump_json())


@docs(tags=["Echo"], summary="Echo", response_models={HTTPStatus.OK: EchoResponse})
async def echo(request: web.Request) -> web.Response:
    """Return the method of the request."""
    return web.json_response(text=EchoResponse(method=request.method).model_dump_json())
