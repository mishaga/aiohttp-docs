"""Class-based views."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs

from .models import Item, ItemBody, ItemPath


class ItemView(web.View):
    """View for one item."""

    @docs(
        tags=["Items"],
        summary="Get an item",
        path_model=ItemPath,
        response_models={HTTPStatus.OK: Item},
    )
    async def get(self) -> web.Response:
        """Return an item."""
        item = Item(id=int(self.request.match_info["item_id"]), title="Thing")
        return web.json_response(text=item.model_dump_json())

    @docs(
        tags=["Items"],
        summary="Update an item",
        path_model=ItemPath,
        body_model=ItemBody,
        response_models={HTTPStatus.OK: Response(model=Item, description="Item updated")},
    )
    async def put(self) -> web.Response:
        """Update an item."""
        body = ItemBody.model_validate_json(await self.request.read())
        item = Item(id=int(self.request.match_info["item_id"]), title=body.title)
        return web.json_response(text=item.model_dump_json())

    @docs(
        tags=["Items"],
        summary="Delete an item",
        path_model=ItemPath,
        response_models={HTTPStatus.NO_CONTENT: Response(description="Item deleted")},
    )
    async def delete(self) -> web.Response:
        """Delete an item."""
        return web.Response(status=HTTPStatus.NO_CONTENT)

    async def options(self) -> web.Response:
        """Methods without `@docs()` are not shown in the documentation."""
        return web.Response(headers={"Allow": "GET, PUT, DELETE, OPTIONS"})
