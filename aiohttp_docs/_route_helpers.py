"""Helpers which collect everything known about a documented route."""

from typing import cast

from aiohttp.typedefs import Handler

from ._base_view import BaseView
from ._constants import DOCS_ATTR_NAME
from ._doc_models import ApiEndpoint
from ._doc_validators import validate_responses
from ._handler_helpers import get_argument_models, get_response_models
from ._inner_models import ResponseInfo, RouteInfo
from ._response_helpers import merge_responses


def get_route_info(*, method: str, path: str, handler: Handler) -> RouteInfo:
    """Describe a route whose handler is decorated with `@docs()`."""
    docs: ApiEndpoint = getattr(handler, DOCS_ATTR_NAME)
    return RouteInfo(
        method=method,
        path=path,
        handler=handler,
        docs=docs,
        responses=merge_responses({}, docs.get("response_models", {})),
    )


def get_base_view_route_info(*, method: str, path: str, handler: Handler, view: type[BaseView]) -> RouteInfo:
    """Describe a method of `BaseView` by its annotations. If there is also `@docs()`, it takes precedence."""
    docs: ApiEndpoint = getattr(handler, DOCS_ATTR_NAME, ApiEndpoint())
    argument_models = get_argument_models(handler)
    argument_docs = {f"{argument}_model": model for argument, model in argument_models.items()}
    annotated_responses = {
        status: ResponseInfo(models=models) for status, models in get_response_models(handler).items()
    }

    if argument_models:
        for status, response in get_invalid_request_responses(view).items():
            # the handler may return its own models with the same status
            annotated = annotated_responses.get(status, ResponseInfo())
            if response.reference and annotated.models:
                continue  # a reference can't be combined with models
            response.models = list(dict.fromkeys([*annotated.models, *response.models]))
            annotated_responses[status] = response

    return RouteInfo(
        method=method,
        path=path,
        handler=handler,
        docs=cast("ApiEndpoint", {**argument_docs, **docs}),
        responses=merge_responses(annotated_responses, docs.get("response_models", {})),
    )


def get_invalid_request_responses(view: type[BaseView]) -> dict[int, ResponseInfo]:
    """Return responses to invalid requests, the view may override them."""
    responses = view.get_invalid_request_responses()
    validate_responses(responses)
    return merge_responses({}, responses)
