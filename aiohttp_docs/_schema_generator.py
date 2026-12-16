from pydantic.json_schema import GenerateJsonSchema, JsonSchemaValue

from ._constants import SCHEMA_REF_PREFIX


class SchemaGenerator(GenerateJsonSchema):
    """Allows fields to refer to components which are not Pydantic models: `json_schema_extra={"$ref": "..."}`."""

    def get_schema_from_definitions(self, json_ref: str) -> JsonSchemaValue | None:  # type: ignore[override]
        """Return None for an unknown component, it is checked later, when all components are known."""
        try:
            return super().get_schema_from_definitions(json_ref)  # type: ignore[arg-type]
        except KeyError:
            if json_ref.startswith(SCHEMA_REF_PREFIX):
                return None
            raise
