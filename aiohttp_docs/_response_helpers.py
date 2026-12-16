"""Helpers for documented responses."""

import inspect
from http import HTTPStatus

from pydantic import BaseModel

from ._doc_models import Response, Responses
from ._inner_models import ResponseInfo


def normalize_response(data: Response | type[BaseModel]) -> Response:
    """Wrap a bare model into a Response."""
    if inspect.isclass(data) and issubclass(data, BaseModel):
        return Response(model=data)
    return data  # type: ignore[return-value]


def merge_responses(annotated: dict[int, ResponseInfo], documented: Responses) -> dict[int, ResponseInfo]:
    """Add documented responses to the annotated ones.

    If a status is in both, then the documented model and description are used, each one only if it is set.
    """
    responses = dict(annotated)

    for status_code, data in documented.items():
        response = normalize_response(data)
        model = response.get("model")
        known = responses.get(int(status_code), ResponseInfo())
        responses[int(status_code)] = ResponseInfo(
            models=[model] if model else known.models,
            description=response.get("description", known.description),
        )

    return responses


def get_status_description(status_code: int) -> str:
    """Return a default description for a status code, including non-standard ones (e.g. 499)."""
    try:
        return HTTPStatus(status_code).phrase
    except ValueError:
        return f"HTTP {int(status_code)}"
