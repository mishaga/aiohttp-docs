"""Request handlers."""

from http import HTTPStatus

from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import Response, docs

from .models import OrdersFilter, OrdersPath, OrdersQuery


@docs(
    tags=["Orders"],
    summary="List user orders",
    path_model=OrdersPath,
    query_model=OrdersQuery,
    response_models={
        HTTPStatus.OK: OrdersFilter,
        HTTPStatus.BAD_REQUEST: Response(description="Invalid parameters"),
    },
)
async def list_orders(request: web.Request) -> web.Response:
    """Return the parameters as they were parsed."""
    try:
        path = OrdersPath.model_validate(dict(request.match_info))
        query = OrdersQuery.model_validate(dict(request.query))
    except ValidationError as e:
        raise web.HTTPBadRequest(text=str(e)) from e

    orders_filter = OrdersFilter(
        user_id=path.user_id,
        date_from=query.date_from,
        status=query.status,
        limit=query.limit,
    )
    return web.json_response(text=orders_filter.model_dump_json())
