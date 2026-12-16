"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs

from .models import ErrorResponse, Report


@docs(
    tags=["Reports"],
    summary="Get a report",
    response_models={
        HTTPStatus.OK: Report,  # only a model, the description is "OK"
        HTTPStatus.NOT_FOUND: Response(model=ErrorResponse, description="Report is not ready yet"),
        429: Response(model=ErrorResponse),  # status code can be an integer, the description is "Too Many Requests"
        499: Response(description="Client closed the connection"),  # non-standard status code
    },
)
async def get_report(_: web.Request) -> web.Response:
    """Return a report."""
    return web.json_response(text=Report(title="Sales", rows_count=100).model_dump_json())


@docs(
    tags=["Reports"],
    summary="Delete a report",
    response_models={
        HTTPStatus.NO_CONTENT: Response(description="Report deleted"),  # response without a body
        HTTPStatus.FORBIDDEN: Response(),  # only a status code, the description is "Forbidden"
    },
)
async def delete_report(_: web.Request) -> web.Response:
    """Delete a report."""
    return web.Response(status=HTTPStatus.NO_CONTENT)
