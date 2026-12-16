"""Helpers."""

from datetime import UTC, date, datetime
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel


def utc_today() -> date:
    """Return current date in UTC."""
    return datetime.now(tz=UTC).date()


def json_response(model: BaseModel, status: HTTPStatus = HTTPStatus.OK) -> web.Response:
    """Serialize a model the same way as it is described in the documentation."""
    return web.json_response(text=model.model_dump_json(by_alias=True), status=status)
