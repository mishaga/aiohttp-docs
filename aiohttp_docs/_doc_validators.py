"""Runtime checks of the `@docs()` arguments."""

from collections.abc import Iterable, Mapping

from ._constants import PARAMETER_MODEL_FIELDS
from ._doc_models import ApiEndpoint, Response, Responses
from ._handler_helpers import is_model
from ._spec_models import Reference

ENDPOINT_FIELDS = ApiEndpoint.__required_keys__ | ApiEndpoint.__optional_keys__
RESPONSE_FIELDS = Response.__required_keys__ | Response.__optional_keys__


def validate_doc_params(doc_params: ApiEndpoint) -> None:
    """Raise TypeError if there are unknown fields in the endpoint or its responses, or something else than models."""
    _validate_fields("docs()", doc_params, ENDPOINT_FIELDS)

    for field in PARAMETER_MODEL_FIELDS:
        if field in doc_params:
            _validate_model(f"`{field}` of docs()", doc_params.get(field))

    if "body_model" in doc_params and not isinstance(doc_params["body_model"], Reference):
        _validate_model("`body_model` of docs()", doc_params["body_model"])

    validate_responses(doc_params.get("response_models", {}))


def validate_responses(responses: Responses) -> None:
    """Raise TypeError if there are unknown fields in the responses, or something else than models."""
    for status_code, response in responses.items():
        source = f"Response for status {int(status_code)}"
        if isinstance(response, Reference):
            continue
        if isinstance(response, Mapping):
            _validate_fields(source, response, RESPONSE_FIELDS)
            if response.get("model") is not None:
                _validate_model(f"{source}: `model`", response["model"])
        else:
            _validate_model(source, response)


def _validate_fields(source: str, fields: Iterable[str], allowed: frozenset[str]) -> None:
    unknown = sorted(set(fields) - allowed)
    if unknown:
        msg = f"{source} got unknown fields: {', '.join(unknown)}. Allowed fields: {', '.join(sorted(allowed))}"
        raise TypeError(msg)


def _validate_model(source: str, model: object) -> None:
    if not is_model(model):
        msg = f"{source} must be a Pydantic model, not {model!r}. Use RootModel for lists and other types"
        raise TypeError(msg)
