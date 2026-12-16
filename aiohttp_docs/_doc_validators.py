"""Runtime checks of the `@docs()` arguments."""

import inspect
from collections.abc import Iterable

from ._doc_models import ApiEndpoint, Response, Responses
from ._spec_models import Reference

ENDPOINT_FIELDS = ApiEndpoint.__required_keys__ | ApiEndpoint.__optional_keys__
RESPONSE_FIELDS = Response.__required_keys__ | Response.__optional_keys__


def validate_doc_params(doc_params: ApiEndpoint) -> None:
    """Raise TypeError if there are unknown fields in the endpoint or its responses."""
    _validate_fields("docs()", doc_params, ENDPOINT_FIELDS)
    validate_responses(doc_params.get("response_models", {}))


def validate_responses(responses: Responses) -> None:
    """Raise TypeError if there are unknown fields in the responses."""
    for status_code, response in responses.items():
        if not inspect.isclass(response) and not isinstance(response, Reference):
            _validate_fields(f"Response for status {int(status_code)}", response, RESPONSE_FIELDS)


def _validate_fields(source: str, fields: Iterable[str], allowed: frozenset[str]) -> None:
    unknown = sorted(set(fields) - allowed)
    if unknown:
        msg = f"{source} got unknown fields: {', '.join(unknown)}. Allowed fields: {', '.join(sorted(allowed))}"
        raise TypeError(msg)
