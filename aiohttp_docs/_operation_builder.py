"""Builds Operation Objects from documented routes, callbacks and webhooks."""

from collections.abc import Collection, Iterable
from typing import Any

from pydantic import BaseModel

from ._callback_helpers import get_callback_info
from ._constants import PATH_ITEM_METHODS
from ._content_helpers import get_request_body_object, get_response_object
from ._doc_models import ApiEndpoint, RequestBody
from ._enums import ParameterType
from ._inner_models import ResponseInfo, RouteInfo
from ._parameter_helpers import get_field_names, get_parameter_examples, get_parameter_name
from ._path_helpers import get_path_names
from ._response_helpers import get_status_description
from ._schema_collector import SchemaCollector
from ._spec_models import Operation, Parameter, PathItem, Reference
from ._wrapped_handler_helpers import get_handler_docstring, is_handler_deprecated


def build_paths(routes: Iterable[RouteInfo], collector: SchemaCollector) -> dict[str, PathItem]:
    """Group operations by their paths."""
    paths: dict[str, PathItem] = {}

    for route_info in routes:
        add_operation(
            path_item=paths.setdefault(route_info.path, PathItem()),
            method=route_info.method,
            operation=extract_operation(route_info, collector),
        )

    for path_item in paths.values():
        # aiohttp adds HEAD to GET by default with the same handler, but IDs must be unique
        if path_item.get and path_item.head and path_item.get.operation_id == path_item.head.operation_id:
            path_item.head.operation_id = None

    return paths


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
    parameters = get_parameters(docs_data=docs_data, path=route_info.path, collector=collector)

    operation = Operation()
    operation.tags = docs_data.get("tags")
    operation.summary = docs_data.get("summary")
    operation.external_docs = docs_data.get("external_docs")
    operation.operation_id = docs_data.get("operation_id")

    if "description" in docs_data:
        operation.description = docs_data["description"]
    elif route_info.handler:
        docstring = get_handler_docstring(route_info.handler)
        if docstring:
            operation.description = docstring

    if "deprecated" in docs_data:
        operation.deprecated = docs_data["deprecated"]
    elif is_handler_deprecated(route_info.handler):
        operation.deprecated = True

    if parameters:
        operation.parameters = parameters

    if "body_model" in docs_data:
        body = docs_data["body_model"]
        operation.request_body = (
            body if isinstance(body, Reference) else get_request_body_object(RequestBody(model=body), collector)
        )

    if route_info.responses:
        operation.responses = get_responses(route_info.responses, collector)

    if callbacks := docs_data.get("callbacks"):
        operation.callbacks = {
            name: callback if isinstance(callback, Reference) else build_paths([get_callback_info(callback)], collector)
            for name, callback in callbacks.items()
        }

    # None means that the global security is applied, and an empty list removes it
    operation.security = docs_data.get("security")

    return operation


def get_responses(
    response_infos: dict[int, ResponseInfo],
    collector: SchemaCollector,
) -> dict[str, dict[str, Any] | Reference]:
    return {
        str(status_code): response.reference
        or get_response_object(
            response,
            default_description=get_status_description(status_code),
            collector=collector,
        )
        for status_code, response in response_infos.items()
    }


def get_parameter_by_type(
    model_class: type[BaseModel],
    parameter_type: ParameterType,
    collector: SchemaCollector,
    path_names: Collection[str] = (),
) -> list[Parameter]:
    """Describe fields of the model.

    If a field can be read by several names, then the one from `path_names` is used, otherwise the one from the schema.
    """
    properties = collector.get_parameter_schema(model_class).get("properties", {})
    parameters = []

    for field_name, field_info in model_class.model_fields.items():
        schema_name = get_parameter_name(field_name, field_info, properties)
        if schema_name is None:
            continue

        field_names = get_field_names(model_class, field_name)
        name = next((name for name in field_names if name in path_names), schema_name)

        parameter = Parameter(
            name=name,
            location=parameter_type,
            required=parameter_type == ParameterType.PATH or field_info.is_required(),
            deprecated=bool(field_info.deprecated),
            schema_={k: v for k, v in properties[schema_name].items() if k not in {"description", "examples"}},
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
    path: str,
    collector: SchemaCollector,
) -> list[Parameter | Reference]:
    parameters: list[Parameter | Reference] = []

    if "path_model" in docs_data:
        parameters.extend(
            get_parameter_by_type(
                model_class=docs_data["path_model"],
                parameter_type=ParameterType.PATH,
                collector=collector,
                path_names=get_path_names(path),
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

    parameters.extend(docs_data.get("parameters", []))

    return parameters
