import inspect
from collections.abc import Generator
from http import HTTPMethod

from aiohttp import hdrs, web
from aiohttp.web_urldispatcher import AbstractRoute
from pydantic import BaseModel

from ._base_view import BaseView
from ._constants import DOCS_ATTR_NAME, OPENAPI_SPEC_VERSION, PATH_ITEM_METHODS
from ._doc_models import ApiEndpoint
from ._enums import ParameterType
from ._inner_models import ResponseInfo, RouteInfo
from ._parameter_helpers import get_parameter_examples, get_parameter_name
from ._response_helpers import get_status_description
from ._route_helpers import get_base_view_route_info, get_route_info
from ._schema_collector import SchemaCollector
from ._security_helpers import validate_security_names
from ._spec_models import (
    Components,
    Info,
    OpenApiSpecification,
    Operation,
    Parameter,
    PathItem,
    SecurityRequirement,
    SecurityScheme,
    Server,
)


def build_openapi_spec(
    app: web.Application,
    *,
    info: Info,
    servers: list[Server] | None = None,
    security_schemes: dict[str, SecurityScheme] | None = None,
    security: list[SecurityRequirement] | None = None,
) -> OpenApiSpecification:
    """Build OpenAPI 3.2 specification from application routes."""
    paths: dict[str, PathItem] = {}
    routes = [route_info for route in app.router.routes() for route_info in extract_route_info(route)]
    validate_security_names(routes, security=security, defined_names=security_schemes or {})
    collector = SchemaCollector(routes)

    for route_info in routes:
        add_operation(
            path_item=paths.setdefault(route_info.path, PathItem()),
            method=route_info.method,
            operation=extract_operation(route_info, collector),
        )

    spec = OpenApiSpecification(
        openapi=OPENAPI_SPEC_VERSION,
        info=info,
        paths=paths,
    )

    if servers:
        spec.servers = servers

    if collector.schemas or security_schemes:
        components = Components()
        if collector.schemas:
            components.schemas = collector.schemas
        if security_schemes:
            components.security_schemes = security_schemes
        spec.components = components

    if security:
        spec.security = security

    return spec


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


def add_operation(path_item: PathItem, method: str, operation: Operation) -> None:
    """Add an operation to the path item."""
    if method in PATH_ITEM_METHODS:
        setattr(path_item, method.lower(), operation)
    else:
        path_item.additional_operations = {
            **(path_item.additional_operations or {}),
            method: operation,
        }


def extract_operation(
    route_info: RouteInfo,
    collector: SchemaCollector,
) -> Operation:
    """Extract OpenAPI path information from a documented route."""
    docs_data = route_info.docs
    parameters = get_parameters(docs_data=docs_data, collector=collector)

    operation = Operation()

    if "tags" in docs_data:
        operation.tags = docs_data["tags"]

    if "summary" in docs_data:
        operation.summary = docs_data["summary"]

    if "description" in docs_data:
        operation.description = docs_data["description"]
    else:
        docstring = inspect.getdoc(route_info.handler)
        if docstring:
            operation.description = docstring

    if "deprecated" in docs_data:
        operation.deprecated = docs_data["deprecated"]
    elif hasattr(route_info.handler, "__deprecated__"):
        operation.deprecated = True

    if parameters:
        operation.parameters = parameters

    if "body_model" in docs_data:
        operation.request_body = get_request_body(
            model_class=docs_data["body_model"],
            required=True,
            collector=collector,
        )

    if route_info.responses:
        operation.responses = get_responses(route_info.responses, collector)

    # None means that the global security is applied, and an empty list removes it
    operation.security = docs_data.get("security")

    return operation


def get_responses(
    response_infos: dict[int, ResponseInfo],
    collector: SchemaCollector,
) -> dict[str, dict]:
    responses = {}

    for status_code, response in response_infos.items():
        response_object: dict = {
            "description": get_status_description(status_code)
            if response.description is None
            else response.description,
        }

        if response.models:
            schemas = [collector.get_response_schema(model_class) for model_class in response.models]
            response_object["content"] = {
                "application/json": {
                    "schema": schemas[0] if len(schemas) == 1 else {"anyOf": schemas},
                },
            }

        responses[str(status_code)] = response_object

    return responses


def get_request_body(
    model_class: type[BaseModel],
    *,
    required: bool,
    collector: SchemaCollector,
) -> dict:
    return {
        "required": required,
        "content": {
            "application/json": {
                "schema": collector.get_body_schema(model_class),
            },
        },
    }


def get_parameter_by_type(
    model_class: type[BaseModel],
    parameter_type: ParameterType,
    collector: SchemaCollector,
) -> list[Parameter]:
    properties = collector.get_parameter_schema(model_class).get("properties", {})
    parameters = []

    for field_name, field_info in model_class.model_fields.items():
        name = get_parameter_name(field_name, field_info, properties)
        if name is None:
            continue

        parameter = Parameter(
            name=name,
            location=parameter_type,
            required=parameter_type == ParameterType.PATH or field_info.is_required(),
            deprecated=bool(field_info.deprecated),
            schema_={k: v for k, v in properties[name].items() if k not in {"description", "examples"}},
        )

        if field_info.description:
            parameter.description = field_info.description

        if field_info.examples:
            parameter.examples = get_parameter_examples(field_info.examples)

        parameters.append(parameter)

    return parameters


def get_parameters(
    docs_data: ApiEndpoint,
    *,
    collector: SchemaCollector,
) -> list[Parameter]:
    parameters = []

    if "path_model" in docs_data:
        parameters.extend(
            get_parameter_by_type(
                model_class=docs_data["path_model"],
                parameter_type=ParameterType.PATH,
                collector=collector,
            ),
        )

    if "query_model" in docs_data:
        parameters.extend(
            get_parameter_by_type(
                model_class=docs_data["query_model"],
                parameter_type=ParameterType.QUERY,
                collector=collector,
            ),
        )

    if "header_model" in docs_data:
        parameters.extend(
            get_parameter_by_type(
                model_class=docs_data["header_model"],
                parameter_type=ParameterType.HEADER,
                collector=collector,
            ),
        )

    if "cookie_model" in docs_data:
        parameters.extend(
            get_parameter_by_type(
                model_class=docs_data["cookie_model"],
                parameter_type=ParameterType.COOKIE,
                collector=collector,
            ),
        )

    return parameters
