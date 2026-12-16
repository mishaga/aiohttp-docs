"""Helpers for documented responses."""

import inspect
from http import HTTPStatus

from pydantic import BaseModel

from ._doc_models import Response, Responses
from ._inner_models import ResponseInfo
from ._spec_models import Reference


def normalize_response(data: Response | type[BaseModel]) -> Response:
    """Wrap a bare model into a Response."""
    if inspect.isclass(data) and issubclass(data, BaseModel):
        return Response(model=data)
    return data  # type: ignore[return-value]


def merge_responses(annotated: dict[int, ResponseInfo], documented: Responses) -> dict[int, ResponseInfo]:
    """Add documented responses to the annotated ones.

    If a status is in both, then each documented field is used only if it is set.
    A documented reference replaces the annotated response.
    """
    responses = dict(annotated)

    for status_code, data in documented.items():
        known = responses.get(int(status_code), ResponseInfo())
        responses[int(status_code)] = get_response_info(data, known=known)

    return responses


def get_response_info(data: Response | Reference | type[BaseModel], *, known: ResponseInfo) -> ResponseInfo:
    """Describe a documented response, fields which are not set are taken from the known one."""
    if isinstance(data, Reference):
        return ResponseInfo(reference=data)

    response = normalize_response(data)
    model = response.get("model")
    return ResponseInfo(
        models=[model] if model else known.models,
        description=response.get("description", known.description),
        headers=response.get("headers", known.headers),
        links=response.get("links", known.links),
    )


def get_status_description(status_code: int) -> str:
    """Return a default description for a status code, including non-standard ones (e.g. 499)."""
    try:
        return HTTPStatus(status_code).phrase
    except ValueError:
        return f"HTTP {int(status_code)}"
