"""Helpers for the Components Object."""

from typing import Any

from ._callback_helpers import get_callback_info
from ._component_models import Components
from ._content_helpers import get_request_body_object, get_response_object
from ._inner_models import ResponseInfo
from ._operation_builder import build_paths
from ._request_body_helpers import normalize_request_body
from ._response_helpers import get_response_info
from ._schema_collector import SchemaCollector
from ._spec_models import SecurityScheme, SpecComponents


def build_components(
    components: Components,
    *,
    security_schemes: dict[str, SecurityScheme] | None,
    collector: SchemaCollector,
) -> SpecComponents:
    """Add components described by a user to the generated schemas. Empty sections are None."""
    return SpecComponents(
        schemas=merge_schemas(collector.schemas, components.schemas) or None,
        responses=get_component_responses(components, collector) or None,
        parameters=components.parameters or None,
        examples=components.examples or None,
        request_bodies={
            name: get_request_body_object(normalize_request_body(body), collector)
            for name, body in components.request_bodies.items()
        }
        or None,
        headers=components.headers or None,
        links=components.links or None,
        callbacks={
            name: build_paths([get_callback_info(callback)], collector)
            for name, callback in components.callbacks.items()
        }
        or None,
        security_schemes=security_schemes or None,
    )


def get_component_responses(components: Components, collector: SchemaCollector) -> dict[str, dict[str, Any]]:
    """Return Response Objects by their names. A name is used as a description if there is no other one."""
    return {
        name: get_response_object(
            get_response_info(response, known=ResponseInfo()),
            default_description=name,
            collector=collector,
        )
        for name, response in components.responses.items()
    }


def merge_schemas(
    generated: dict[str, dict[str, Any]],
    described: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Raise ValueError if a schema described by a user would replace a generated one."""
    conflicts = sorted(generated.keys() & described.keys())
    if conflicts:
        msg = f"Schemas in `components` have the same names as Pydantic models: {', '.join(conflicts)}"
        raise ValueError(msg)
    return generated | described
