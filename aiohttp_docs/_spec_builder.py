import inspect
from collections.abc import Generator
from http import HTTPMethod

from aiohttp import hdrs, web
from aiohttp.web_urldispatcher import AbstractRoute

from ._base_view import BaseView
from ._callback_helpers import add_callback_infos, get_callback_info, get_webhook_infos
from ._component_helpers import build_components
from ._component_models import Components
from ._constants import DOCS_ATTR_NAME, OPENAPI_SPEC_VERSION, PATH_ITEM_METHODS
from ._doc_models import Webhook
from ._inner_models import RouteInfo
from ._link_helpers import validate_links, validate_operation_ids
from ._operation_builder import build_paths
from ._reference_helpers import validate_references
from ._route_helpers import get_base_view_route_info, get_route_info
from ._schema_collector import SchemaCollector
from ._security_helpers import validate_security_names
from ._spec_models import (
    ExternalDocumentation,
    Info,
    OpenApiSpecification,
    SecurityRequirement,
    SecurityScheme,
    Server,
    Tag,
)
from ._tag_helpers import validate_tags


def build_openapi_spec(  # noqa: PLR0913
    app: web.Application,
    *,
    info: Info,
    servers: list[Server] | None = None,
    security_schemes: dict[str, SecurityScheme] | None = None,
    security: list[SecurityRequirement] | None = None,
    tags: list[Tag] | None = None,
    external_docs: ExternalDocumentation | None = None,
    components: Components | None = None,
    webhooks: list[Webhook] | None = None,
) -> OpenApiSpecification:
    """Build OpenAPI 3.2 specification from application routes."""
    routes = [route_info for route in app.router.routes() for route_info in extract_route_info(route)]
    components = components or Components()
    webhook_infos = get_webhook_infos(webhooks or [])
    component_callback_infos = [get_callback_info(callback) for callback in components.callbacks.values()]
    collector = SchemaCollector(
        routes=add_callback_infos([*routes, *webhook_infos, *component_callback_infos]),
        components=components,
    )
    spec_components = build_components(components, security_schemes=security_schemes, collector=collector)

    spec = OpenApiSpecification(
        openapi=OPENAPI_SPEC_VERSION,
        info=info,
        paths=build_paths(routes, collector),
        external_docs=external_docs,
    )

    if servers:
        spec.servers = servers

    if any(section for _, section in spec_components):
        spec.components = spec_components

    if security:
        spec.security = security

    if tags:
        spec.tags = tags

    if webhooks:
        spec.webhooks = build_paths(webhook_infos, collector)

    validate_spec(spec)

    return spec


def validate_spec(spec: OpenApiSpecification) -> None:
    """Raise ValueError if parts of the specification refer to something that doesn't exist, or are ambiguous."""
    validate_security_names(spec)
    validate_tags(spec.tags or [])
    validate_references(spec)
    validate_operation_ids(spec)
    validate_links(spec)


def extract_route_info(route: AbstractRoute) -> Generator[RouteInfo]:
    """Find documented handlers of the route."""
    if route.resource is None:
        return

    path = route.resource.canonical
    is_any_method = route.method == hdrs.METH_ANY

    if inspect.isclass(route.handler):
        for method in HTTPMethod if is_any_method else (route.method,):
            handler = getattr(route.handler, method.lower(), None)
            if handler is None:
                continue
            if issubclass(route.handler, BaseView):
                # the other methods are not allowed by the view
                if method in route.handler._argument_models:  # noqa: SLF001
                    yield get_base_view_route_info(method=method, path=path, handler=handler, view=route.handler)
            elif hasattr(handler, DOCS_ATTR_NAME):
                yield get_route_info(method=method, path=path, handler=handler)

    elif hasattr(route.handler, DOCS_ATTR_NAME):
        for method in PATH_ITEM_METHODS if is_any_method else (route.method,):
            yield get_route_info(method=method, path=path, handler=route.handler)
