"""Handlers of items."""

from decimal import Decimal
from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs
from examples.comprehensive.helpers import json_response
from examples.comprehensive.models.common import ErrorResponse
from examples.comprehensive.models.items import Category, ItemResponse, PathItem, UpdateItemRequest


class ItemView(web.View):
    """CRUD view for items."""

    @docs(
        tags=["Items"],
        summary="Get item by ID",
        path_model=PathItem,
        response_models={
            HTTPStatus.OK: ItemResponse,
            HTTPStatus.NOT_FOUND: Response(model=ErrorResponse, description="Item not found"),
        },
    )
    async def get(self) -> web.Response:
        """Retrieve a single item."""
        path = PathItem.model_validate(dict(self.request.match_info))
        return json_response(ItemResponse(id=path.item_id, title="Book", price=Decimal("9.99"), in_stock=True))

    @docs(
        tags=["Items"],
        summary="Update item",
        path_model=PathItem,
        body_model=UpdateItemRequest,
        response_models={
            HTTPStatus.OK: Response(model=ItemResponse, description="Item updated"),
            HTTPStatus.NOT_FOUND: ErrorResponse,
        },
    )
    async def put(self) -> web.Response:
        """Update an existing item."""
        path = PathItem.model_validate(dict(self.request.match_info))
        body = UpdateItemRequest.model_validate_json(await self.request.read())
        item = ItemResponse(id=path.item_id, title="Book", price=Decimal("9.99"), in_stock=True)
        return json_response(item.model_copy(update=body.model_dump(exclude_none=True)))

    @docs(
        tags=["Items"],
        summary="Delete item",
        path_model=PathItem,
        response_models={
            HTTPStatus.NO_CONTENT: Response(description="Item deleted"),
            HTTPStatus.NOT_FOUND: ErrorResponse,
        },
    )
    async def delete(self) -> web.Response:
        """Delete an item."""
        return web.Response(status=HTTPStatus.NO_CONTENT)


@docs(
    tags=["Items"],
    summary="Get a category tree",
    response_models={
        HTTPStatus.OK: Category,
    },
)
async def category_tree(_: web.Request) -> web.Response:
    """Return a recursive model."""
    return json_response(Category(title="Books", children=[Category(title="Fiction")]))
