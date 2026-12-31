from collections.abc import Iterable
from typing import Any

from pydantic import BaseModel
from pydantic.json_schema import JsonSchemaMode, models_json_schema

from ._component_models import Components
from ._constants import SCHEMA_REF_PREFIX
from ._inner_models import RouteInfo
from ._request_body_helpers import normalize_request_body
from ._response_helpers import normalize_response
from ._schema_generator import SchemaGenerator
from ._schema_helpers import filter_reachable_schemas
from ._spec_models import Reference


class SchemaCollector:
    """Generates schemas of all documented Pydantic models for the OpenAPI components/schemas section.

    All models are processed in one go, so Pydantic can give unique names to different models with the same name,
    and to the input and output versions of one model if they differ.
    """

    def __init__(self, routes: Iterable[RouteInfo], components: Components) -> None:
        # dicts are used as ordered sets
        component_models: dict[tuple[type[BaseModel], JsonSchemaMode], None] = {}
        parameter_models: dict[tuple[type[BaseModel], JsonSchemaMode], None] = {}

        for route in routes:
            endpoint = route.docs
            for parameter_model in (
                endpoint.get("path_model"),
                endpoint.get("query_model"),
                endpoint.get("header_model"),
                endpoint.get("cookie_model"),
            ):
                if parameter_model:
                    parameter_models[parameter_model, "validation"] = None

            body_model = endpoint.get("body_model")
            if body_model and not isinstance(body_model, Reference):
                component_models[body_model, "validation"] = None

            for response in route.responses.values():
                for response_model in response.models:
                    component_models[response_model, "serialization"] = None

        for body in components.request_bodies.values():
            component_models[normalize_request_body(body)["model"], "validation"] = None

        for component_response in components.responses.values():
            if component_response_model := normalize_response(component_response).get("model"):
                component_models[component_response_model, "serialization"] = None

        self._model_schemas, definitions = models_json_schema(
            list(component_models | parameter_models),
            ref_template=f"{SCHEMA_REF_PREFIX}{{model}}",
            schema_generator=SchemaGenerator,
        )
        self._definitions: dict[str, dict[str, Any]] = definitions.get("$defs", {})

        # Parameter models are described field by field, so the models themselves are not needed in components
        self.schemas = filter_reachable_schemas(
            roots=[
                *(self._model_schemas[key] for key in component_models),
                *(self.get_parameter_schema(model) for model, _ in parameter_models),
            ],
            definitions=self._definitions,
        )

    def get_body_schema(self, model_class: type[BaseModel]) -> dict[str, Any]:
        """Return a schema ($ref) of a request body model."""
        return self._model_schemas[model_class, "validation"]

    def get_response_schema(self, model_class: type[BaseModel]) -> dict[str, Any]:
        """Return a schema ($ref) of a response model."""
        return self._model_schemas[model_class, "serialization"]

    def get_parameter_schema(self, model_class: type[BaseModel]) -> dict[str, Any]:
        """Return a full schema of a parameter model, so individual field schemas can be extracted from it."""
        schema = self._model_schemas[model_class, "validation"]
        name = schema.get("$ref", "").removeprefix(SCHEMA_REF_PREFIX)
        return self._definitions.get(name, schema)
