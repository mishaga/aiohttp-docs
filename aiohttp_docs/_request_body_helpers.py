"""Helpers for documented request bodies."""

import inspect

from pydantic import BaseModel

from ._doc_models import RequestBody


def normalize_request_body(data: RequestBody | type[BaseModel]) -> RequestBody:
    """Wrap a bare model into a RequestBody."""
    if inspect.isclass(data) and issubclass(data, BaseModel):
        return RequestBody(model=data)
    return data  # type: ignore[return-value]
