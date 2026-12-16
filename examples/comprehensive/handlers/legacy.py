"""Deprecated handlers (both styles)."""

from http import HTTPStatus
from warnings import deprecated

from aiohttp import web

from aiohttp_docs import docs
from examples.comprehensive.helpers import json_response
from examples.comprehensive.models.legacy import LegacyUsersResponse
from examples.comprehensive.models.orders import OrderListResponse


@docs(
    tags=["Legacy"],
    summary="List users (old)",
    deprecated=True,
    response_models={
        HTTPStatus.OK: LegacyUsersResponse,
    },
)
async def legacy_list_users(_: web.Request) -> web.Response:
    """Old user listing endpoint — use GET /users instead."""
    return json_response(LegacyUsersResponse(users=["John"]))


@deprecated("Use GET /user/{id}/orders instead")
@docs(
    tags=["Legacy"],
    summary="Get user orders (old)",
    response_models={
        HTTPStatus.OK: OrderListResponse,
    },
)
async def legacy_user_orders(_: web.Request) -> web.Response:
    """Old user orders endpoint."""
    return json_response(OrderListResponse(items=[], total=0))
