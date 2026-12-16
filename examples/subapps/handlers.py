"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .models import ShopInfo, Stats


@docs(tags=["Shop"], summary="Get information about the shop", response_models={HTTPStatus.OK: ShopInfo})
async def shop_info(_: web.Request) -> web.Response:
    """Return information about the shop."""
    return web.json_response(text=ShopInfo(title="Book shop").model_dump_json())


@docs(tags=["Admin"], summary="Get statistics", response_models={HTTPStatus.OK: Stats})
async def admin_stats(_: web.Request) -> web.Response:
    """Return statistics."""
    return web.json_response(text=Stats(users_count=100).model_dump_json())
