import inspect
from collections.abc import Generator

from aiohttp import hdrs, web
from aiohttp.web_urldispatcher import AbstractRoute

from ._callback_helpers import add_callback_infos, get_callback_info, get_webhook_infos
from ._component_helpers import build_components
from ._component_models import Components
from ._constants import OPENAPI_SPEC_VERSION, PATH_ITEM_METHODS
from ._doc_models import Webhook
from ._inner_models import RouteInfo
from ._link_helpers import validate_links, validate_operation_ids
from ._operation_builder import build_paths
from ._path_helpers import add_missing_path_parameters, validate_path_parameters
from ._reference_helpers import validate_references
from ._route_helpers import drop_shadowed_routes, get_route_info, get_route_methods, get_typed_view_route_info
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
from ._typed_view import TypedView
from ._wrapped_handler_helpers import get_handler_docs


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
    routes = drop_shadowed_routes(
        route_info for route in app.router.routes() for route_info in extract_route_info(route)
    )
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

    add_missing_path_parameters(spec)
    validate_spec(spec)

    return spec


def validate_spec(spec: OpenApiSpecification) -> None:
    """Raise ValueError if parts of the specification refer to something that doesn't exist, or are ambiguous."""
    validate_security_names(spec)
    validate_tags(spec.tags or [])
    validate_references(spec)
    validate_path_parameters(spec)
    validate_operation_ids(spec)
    validate_links(spec)


def extract_route_info(route: AbstractRoute) -> Generator[RouteInfo]:
    """Find documented handlers of the route."""
    if route.resource is None:
        return

    path = route.resource.canonical

    if inspect.isclass(route.handler):
        for method in get_route_methods(route, all_methods=sorted(hdrs.METH_ALL)):
            handler = getattr(route.handler, method.lower(), None)
            if handler is None or method not in hdrs.METH_ALL:  # views respond with 405 to the other methods
                continue
            if issubclass(route.handler, TypedView):
                # the other methods are not allowed by the view
                if method in route.handler._argument_models:  # noqa: SLF001
                    yield get_typed_view_route_info(method=method, path=path, handler=handler, view=route.handler)
            elif (docs := get_handler_docs(handler)) is not None:
                yield get_route_info(method=method, path=path, handler=handler, docs=docs)

    elif (docs := get_handler_docs(route.handler)) is not None:
        for method in get_route_methods(route, all_methods=PATH_ITEM_METHODS):
            yield get_route_info(method=method, path=path, handler=route.handler, docs=docs)
