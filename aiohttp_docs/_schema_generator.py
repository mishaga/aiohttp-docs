from pydantic.json_schema import GenerateJsonSchema, JsonSchemaValue
from pydantic_core import core_schema

from ._constants import SCHEMA_REF_PREFIX


class SchemaGenerator(GenerateJsonSchema):
    """Generates schemas of Pydantic models for the specification.

    Fields can refer to components which are not Pydantic models: `json_schema_extra={"$ref": "..."}`.
    """

    def default_schema(self, schema: core_schema.WithDefaultSchema) -> JsonSchemaValue:
        """Omit `"default": null`.

        `None` usually means that there is no value, and the field is already described as an optional one.
        Generators of clients (e.g. openapi-typescript) make fields with any default value required.
        """
        json_schema = super().default_schema(schema)
        if "default" in json_schema and json_schema["default"] is None:
            del json_schema["default"]
        return json_schema

    def get_schema_from_definitions(self, json_ref: str) -> JsonSchemaValue | None:  # type: ignore[override]
        """Return None for an unknown component, it is checked later, when all components are known."""
        try:
            return super().get_schema_from_definitions(json_ref)  # type: ignore[arg-type]
        except KeyError:
            if json_ref.startswith(SCHEMA_REF_PREFIX):
                return None
            raise
