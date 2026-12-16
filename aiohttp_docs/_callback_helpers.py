"""Helpers for callbacks and webhooks: requests which are described without handlers."""

from collections import Counter
from collections.abc import Generator, Iterable

from ._doc_models import ApiEndpoint, Callback, Webhook
from ._inner_models import RouteInfo
from ._response_helpers import merge_responses


def get_callback_info(callback: Callback) -> RouteInfo:
    """Describe a callback as a route."""
    return _get_request_info(method=callback.method, path=callback.url, endpoint=callback.endpoint)


def get_webhook_infos(webhooks: list[Webhook]) -> list[RouteInfo]:
    """Describe webhooks as routes. Raises ValueError if one request is described several times."""
    counter = Counter(f"{webhook.method} {webhook.name}" for webhook in webhooks)
    duplicates = [request for request, count in counter.items() if count > 1]
    if duplicates:
        msg = f"Duplicated webhooks: {', '.join(duplicates)}"
        raise ValueError(msg)

    return [
        _get_request_info(method=webhook.method, path=webhook.name, endpoint=webhook.endpoint) for webhook in webhooks
    ]


def add_callback_infos(routes: Iterable[RouteInfo]) -> Generator[RouteInfo]:
    """Return the routes together with their callbacks, and callbacks of these callbacks."""
    for route_info in routes:
        yield route_info
        yield from add_callback_infos(
            get_callback_info(callback)
            for callback in route_info.docs.get("callbacks", {}).values()
            if isinstance(callback, Callback)
        )


def _get_request_info(*, method: str, path: str, endpoint: ApiEndpoint) -> RouteInfo:
    return RouteInfo(
        method=method,
        path=path,
        handler=None,
        docs=endpoint,
        responses=merge_responses({}, endpoint.get("response_models", {})),
    )
