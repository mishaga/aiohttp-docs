from pydantic import BaseModel, ConfigDict


class SpecBaseModel(BaseModel):
    """Base for OpenAPI structures: unknown fields are errors, otherwise typos would be silently lost."""

    model_config = ConfigDict(extra="forbid")
