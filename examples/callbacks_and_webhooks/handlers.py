"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .constants import REPORT_READY
from .models import ReportRequest, ReportStatus


@docs(
    tags=["Reports"],
    summary="Order a report",
    body_model=ReportRequest,
    response_models={HTTPStatus.ACCEPTED: ReportStatus},
    callbacks={"reportReady": REPORT_READY},
)
async def create_report(request: web.Request) -> web.Response:
    """Start making a report. The example only describes the callback, and doesn't send it."""
    ReportRequest.model_validate_json(await request.read())
    return web.json_response(
        text=ReportStatus(id=1, status="in progress").model_dump_json(),
        status=HTTPStatus.ACCEPTED,
    )
