"""Middlewares."""

from http import HTTPStatus

from aiohttp import web
from aiohttp.typedefs import Handler
from pydantic import ValidationError

from .helpers import json_response
from .models.common import ErrorResponse


@web.middleware
async def validation_errors(request: web.Request, handler: Handler) -> web.StreamResponse:
    """Convert Pydantic errors to the documented response."""
    try:
        return await handler(request)
    except ValidationError as e:
        return json_response(ErrorResponse(error_message=str(e)), status=HTTPStatus.BAD_REQUEST)
