"""Helpers which describe content of requests and responses."""

from typing import Any

from ._doc_models import RequestBody
from ._inner_models import ResponseInfo
from ._schema_collector import SchemaCollector


def get_response_object(
    response: ResponseInfo,
    *,
    default_description: str,
    collector: SchemaCollector,
) -> dict[str, Any]:
    """Return a Response Object."""
    response_object: dict[str, Any] = {
        "description": default_description if response.description is None else response.description,
    }

    if response.headers:
        response_object["headers"] = response.headers

    if response.models:
        schemas = [collector.get_response_schema(model_class) for model_class in response.models]
        response_object["content"] = {
            "application/json": {
                "schema": schemas[0] if len(schemas) == 1 else {"anyOf": schemas},
            },
        }

    if response.links:
        response_object["links"] = response.links

    return response_object


def get_request_body_object(body: RequestBody, collector: SchemaCollector) -> dict[str, Any]:
    """Return a Request Body Object."""
    body_object: dict[str, Any] = {
        "required": body.get("required", True),
        "content": {
            "application/json": {
                "schema": collector.get_body_schema(body["model"]),
            },
        },
    }

    if "description" in body:
        body_object["description"] = body["description"]

    return body_object
