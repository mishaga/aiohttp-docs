from collections.abc import Iterable

from pydantic import BaseModel
from pydantic.json_schema import JsonSchemaMode, models_json_schema

from ._constants import SCHEMA_REF_PREFIX
from ._doc_models import ApiEndpoint
from ._response_helpers import normalize_response
from ._schema_helpers import filter_reachable_schemas


class SchemaCollector:
    """Generates schemas of all documented Pydantic models for the OpenAPI components/schemas section.

    All models are processed in one go, so Pydantic can give unique names to different models with the same name,
    and to the input and output versions of one model if they differ.
    """

    def __init__(self, endpoints: Iterable[ApiEndpoint]) -> None:
        # dicts are used as ordered sets
        component_models: dict[tuple[type[BaseModel], JsonSchemaMode], None] = {}
        parameter_models: dict[tuple[type[BaseModel], JsonSchemaMode], None] = {}

        for endpoint in endpoints:
            for parameter_model in (
                endpoint.get("path_model"),
                endpoint.get("query_model"),
                endpoint.get("header_model"),
                endpoint.get("cookie_model"),
            ):
                if parameter_model:
                    parameter_models[parameter_model, "validation"] = None

            if "body_model" in endpoint:
                component_models[endpoint["body_model"], "validation"] = None

            for response in endpoint["response_models"].values():
                response_model = normalize_response(response).get("model")
                if response_model:
                    component_models[response_model, "serialization"] = None

        self._model_schemas, definitions = models_json_schema(
            list(component_models | parameter_models),
            ref_template=f"{SCHEMA_REF_PREFIX}{{model}}",
        )
        self._definitions: dict[str, dict] = definitions.get("$defs", {})

        # Parameter models are described field by field, so the models themselves are not needed in components
        self.schemas = filter_reachable_schemas(
            roots=[
                *(self._model_schemas[key] for key in component_models),
                *(self.get_parameter_schema(model) for model, _ in parameter_models),
            ],
            definitions=self._definitions,
        )

    def get_body_schema(self, model_class: type[BaseModel]) -> dict:
        """Return a schema ($ref) of a request body model."""
        return self._model_schemas[model_class, "validation"]

    def get_response_schema(self, model_class: type[BaseModel]) -> dict:
        """Return a schema ($ref) of a response model."""
        return self._model_schemas[model_class, "serialization"]

    def get_parameter_schema(self, model_class: type[BaseModel]) -> dict:
        """Return a full schema of a parameter model, so individual field schemas can be extracted from it."""
        schema = self._model_schemas[model_class, "validation"]
        name = schema.get("$ref", "").removeprefix(SCHEMA_REF_PREFIX)
        return self._definitions.get(name, schema)
