"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .models import Rectangle


@docs(
    tags=["Rectangles"],
    summary="Create a rectangle",
    body_model=Rectangle,
    response_models={HTTPStatus.CREATED: Rectangle},
)
async def create_rectangle(request: web.Request) -> web.Response:
    """Return the same rectangle with its area."""
    rectangle = Rectangle.model_validate_json(await request.read())
    return web.json_response(text=rectangle.model_dump_json(by_alias=True), status=HTTPStatus.CREATED)
