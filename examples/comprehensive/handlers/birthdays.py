"""Handlers of birthdays."""

from datetime import date
from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs
from examples.comprehensive.helpers import json_response
from examples.comprehensive.models.birthdays import Birthdays


@docs(
    tags=["Birthdays"],
    summary="Get birthdays list",
    security=[],  # public endpoint
    response_models={
        HTTPStatus.OK: Birthdays,
    },
)
async def birthdays_list(_: web.Request) -> web.Response:
    """Return birthdays list."""
    return json_response(Birthdays({"John": date(1990, 1, 1)}))
