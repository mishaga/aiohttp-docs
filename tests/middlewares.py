"""Middlewares for tests of `TypedView`."""

from http import HTTPStatus

from aiohttp import web
from aiohttp.typedefs import Handler

from aiohttp_docs import InvalidRequestError


@web.middleware
async def invalid_request_middleware(request: web.Request, handler: Handler) -> web.StreamResponse:
    """Respond to invalid requests in another format."""
    try:
        return await handler(request)
    except InvalidRequestError as e:
        (error,) = e.validation_error.errors()
        return web.json_response(
            {"argument": e.argument, "loc": error["loc"]},
            status=HTTPStatus.UNPROCESSABLE_ENTITY,
        )
