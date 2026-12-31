"""Helpers for documented parameters."""

from typing import Any

from pydantic import AliasChoices, AliasPath, BaseModel
from pydantic.fields import FieldInfo

from ._constants import EXAMPLE_VALUE_FIELDS
from ._spec_models import Example, Reference


def get_alias_names(field_info: FieldInfo) -> list[str]:
    """Return all aliases by which the field can be read from a request."""
    alias = field_info.validation_alias
    candidates: list[Any] = alias.choices if isinstance(alias, AliasChoices) else [alias]
    candidates = [c.path[0] if isinstance(c, AliasPath) and len(c.path) == 1 else c for c in candidates]
    return [name for name in candidates if isinstance(name, str)]


def get_field_names(model_class: type[BaseModel], field_name: str) -> list[str]:
    """Return all names by which the field can be read from a request: aliases, and its own name if it is allowed."""
    field_info = model_class.model_fields[field_name]
    config = model_class.model_config
    names = get_alias_names(field_info)
    if field_info.validation_alias is None or config.get("validate_by_name") or config.get("populate_by_name"):
        names.append(field_name)
    return names


def get_parameter_name(field_name: str, field_info: FieldInfo, properties: dict[str, dict[str, Any]]) -> str | None:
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
        elif is_example_object(raw_example):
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


def is_example_object(raw_example: Any, /) -> bool:  # noqa: ANN401
    """Check if the example is a dict with fields of `Example`, and not just a value which is a dict."""
    return (
        isinstance(raw_example, dict)
        and raw_example.keys() <= Example.model_fields.keys()
        and not raw_example.keys().isdisjoint(EXAMPLE_VALUE_FIELDS)
    )
