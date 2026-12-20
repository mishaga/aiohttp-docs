"""Helpers which collect everything known about a documented route."""

from collections.abc import Iterable
from typing import cast

from aiohttp import hdrs
from aiohttp.typedefs import Handler
from aiohttp.web_urldispatcher import AbstractRoute

from ._doc_models import ApiEndpoint
from ._doc_validators import validate_responses
from ._handler_helpers import get_argument_models, get_response_models
from ._inner_models import ResponseInfo, RouteInfo
from ._response_helpers import merge_responses
from ._typed_view import TypedView
from ._wrapped_handler_helpers import get_handler_docs


def get_route_methods(route: AbstractRoute, *, all_methods: Iterable[str]) -> list[str]:
    """Return methods handled by the route.

    A route with any method (`*`) doesn't get requests with the methods which have their own routes in its resource.
    """
    if route.method != hdrs.METH_ANY:
        return [route.method]

    own_methods = {other.method for other in route.resource or ()}
    return [method for method in all_methods if method not in own_methods]


def drop_shadowed_routes(routes: Iterable[RouteInfo]) -> list[RouteInfo]:
    """Leave one route for each method and path, the first one, as aiohttp looks for a handler in the same order.

    Paths may be the same if they differ only in regular expressions: `/{id:[0-9]+}` and `/{id}`.
    """
    unique: dict[tuple[str, str], RouteInfo] = {}
    for route_info in routes:
        unique.setdefault((route_info.method, route_info.path), route_info)
    return list(unique.values())


def get_route_info(*, method: str, path: str, handler: Handler, docs: ApiEndpoint) -> RouteInfo:
    """Describe a route whose handler is decorated with `@docs()`."""
    return RouteInfo(
        method=method,
        path=path,
        handler=handler,
        docs=docs,
        responses=merge_responses({}, docs.get("response_models", {})),
    )


def get_typed_view_route_info(*, method: str, path: str, handler: Handler, view: type[TypedView]) -> RouteInfo:
    """Describe a method of `TypedView` by its annotations. If there is also `@docs()`, it takes precedence."""
    docs = get_handler_docs(handler) or ApiEndpoint()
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


def get_invalid_request_responses(view: type[TypedView]) -> dict[int, ResponseInfo]:
    """Return responses to invalid requests, the view may override them."""
    responses = view.get_invalid_request_responses()
    validate_responses(responses)
    return merge_responses({}, responses)
