"""Handlers of orders."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs
from examples.comprehensive.helpers import json_response
from examples.comprehensive.models.common import ErrorResponse, PathUser
from examples.comprehensive.models.orders import (
    AuthHeader,
    LocaleCookie,
    Order,
    OrderListResponse,
    OrdersQuery,
    OrdersSearchRequest,
)


class OrdersController:
    """Controller: its bound methods are handlers."""

    def __init__(self, orders: list[Order]) -> None:
        """Save dependencies."""
        self._orders = orders

    @docs(
        tags=["Orders"],
        summary="List orders",
        description="Retrieve orders filtered by date range, status, and minimum amount.",
        path_model=PathUser,
        query_model=OrdersQuery,
        header_model=AuthHeader,
        cookie_model=LocaleCookie,
        response_models={
            HTTPStatus.OK: OrderListResponse,
            HTTPStatus.BAD_REQUEST: ErrorResponse,
            HTTPStatus.UNAUTHORIZED: Response(model=ErrorResponse, description="Invalid or missing API key"),
        },
    )
    async def list_orders(self, request: web.Request) -> web.Response:
        """List orders for a user."""
        if "X-Api-Key" not in request.headers:
            return json_response(ErrorResponse(error_message="No API key"), status=HTTPStatus.UNAUTHORIZED)

        query = OrdersQuery.model_validate(dict(request.query))
        orders = [
            order
            for order in self._orders
            if query.date_from <= order.created_at.date() <= query.date_to
            and query.status in {None, order.status}
            and order.amount >= (query.min_amount or 0)
        ]
        return json_response(OrderListResponse(items=orders, total=len(orders)))

    @docs(
        tags=["Orders"],
        summary="Search orders",
        body_model=OrdersSearchRequest,
        response_models={
            HTTPStatus.OK: OrderListResponse,
            HTTPStatus.BAD_REQUEST: ErrorResponse,
        },
    )
    async def search_orders(self, request: web.Request) -> web.Response:
        """Search orders with the `QUERY` method: it is like `GET`, but with a body."""
        body = OrdersSearchRequest.model_validate_json(await request.read())
        orders = [order for order in self._orders if order.id in body.ids or order.status in body.statuses]
        return json_response(OrderListResponse(items=orders, total=len(orders)))
