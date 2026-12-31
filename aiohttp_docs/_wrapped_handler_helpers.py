"""Helpers which find documentation of handlers wrapped in `functools.partial` and decorators."""

import inspect
from collections.abc import Generator
from functools import partial
from typing import Any

from ._constants import DOCS_ATTR_NAME
from ._doc_models import ApiEndpoint


def get_handler_docs(handler: object) -> ApiEndpoint | None:
    """Return arguments of `@docs()`, or None if the handler is not decorated."""
    for item in unwrap_handler(handler):
        if hasattr(item, DOCS_ATTR_NAME):
            docs: ApiEndpoint = getattr(item, DOCS_ATTR_NAME)
            return docs
    return None


def get_handler_docstring(handler: object) -> str | None:
    """Return a docstring of the handler, the one of `partial` itself is skipped."""
    partial_docstring = inspect.getdoc(partial)
    docstrings = (inspect.getdoc(item) for item in unwrap_handler(handler))
    return next((docstring for docstring in docstrings if docstring != partial_docstring), None)


def is_handler_deprecated(handler: object) -> bool:
    """Check if the handler is decorated with `@deprecated`."""
    return any(hasattr(item, "__deprecated__") for item in unwrap_handler(handler))


def unwrap_handler(handler: Any) -> Generator[Any]:  # noqa: ANN401
    """Yield the handler and everything it wraps, the outermost is the first."""
    while handler is not None:
        yield handler
        handler = handler.func if isinstance(handler, partial) else getattr(handler, "__wrapped__", None)
