"""Helpers for documented parameters."""

from typing import Any

from pydantic import AliasChoices, AliasPath
from pydantic.fields import FieldInfo

from ._spec_models import Example, Reference


def get_alias_names(field_info: FieldInfo) -> list[str]:
    """Return all aliases by which the field can be read from a request."""
    alias = field_info.validation_alias
    candidates: list[Any] = alias.choices if isinstance(alias, AliasChoices) else [alias]
    candidates = [c.path[0] if isinstance(c, AliasPath) and len(c.path) == 1 else c for c in candidates]
    return [name for name in candidates if isinstance(name, str)]


def get_parameter_name(field_name: str, field_info: FieldInfo, properties: dict[str, dict]) -> str | None:
    """Return the name by which the field is read from a request.

    Returns None if the field is excluded from the schema (e.g. with `SkipJsonSchema`).
    """
    for name in (*get_alias_names(field_info), field_name):
        if name in properties:
            return name

    return None


def get_parameter_examples(raw_examples: list[Any]) -> dict[str, Example | Reference]:
    """Convert examples of a Pydantic field to named OpenAPI examples."""
    examples: dict[str, Example | Reference] = {}

    for index, raw_example in enumerate(raw_examples, start=1):
        if isinstance(raw_example, Reference):
            examples[raw_example.ref.rpartition("/")[-1]] = raw_example
            continue

        if isinstance(raw_example, Example):
            example = raw_example
        elif isinstance(raw_example, dict) and raw_example and raw_example.keys() <= Example.model_fields.keys():
            example = Example.model_validate(raw_example)
        else:
            example = Example(value=raw_example)

        if example.summary:
            name = example.summary
        elif example.value is not None:
            name = str(example.value)
        else:
            name = example.description or f"Example {index}"

        if name in examples:
            name = f"{name} ({index})"
        examples[name] = example

    return examples
