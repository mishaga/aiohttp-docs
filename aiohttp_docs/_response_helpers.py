"""Helpers for documented responses."""

import inspect
from http import HTTPStatus

from pydantic import BaseModel

from ._doc_models import Response


def normalize_response(data: Response | type[BaseModel]) -> Response:
    """Wrap a bare model into a Response."""
    if inspect.isclass(data) and issubclass(data, BaseModel):
        return Response(model=data)
    return data  # type: ignore[return-value]


def get_status_description(status_code: int) -> str:
    """Return a default description for a status code, including non-standard ones (e.g. 499)."""
    try:
        return HTTPStatus(status_code).phrase
    except ValueError:
        return f"HTTP {int(status_code)}"
