"""Helpers for traversing generated JSON schemas."""

from collections.abc import Generator
from typing import Any

from ._constants import SCHEMA_DATA_KEYWORDS, SCHEMA_MAPPING_KEYWORDS, SCHEMA_REF_PREFIX


def find_schema_names(obj: Any) -> Generator[str]:  # noqa: ANN401
    """Recursively find names of all component schemas referenced from the object."""
    if isinstance(obj, dict):
        ref = obj.get("$ref")
        if isinstance(ref, str) and ref.startswith(SCHEMA_REF_PREFIX):
            # the reference may point to a part of the schema, e.g. `User/properties/id`
            yield ref.removeprefix(SCHEMA_REF_PREFIX).partition("/")[0]
        for key, value in obj.items():
            if key in SCHEMA_MAPPING_KEYWORDS and isinstance(value, dict):
                yield from find_schema_names(list(value.values()))
            elif key not in SCHEMA_DATA_KEYWORDS:
                yield from find_schema_names(value)

    elif isinstance(obj, list):
        for item in obj:
            yield from find_schema_names(item)


def filter_reachable_schemas(
    roots: list[dict[str, Any]],
    definitions: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Return only definitions which are referenced (directly or not) from the root schemas."""
    reachable: set[str] = set()
    queue = list(find_schema_names(roots))

    while queue:
        name = queue.pop()
        if name in definitions and name not in reachable:
            reachable.add(name)
            queue.extend(find_schema_names(definitions[name]))

    return {name: schema for name, schema in definitions.items() if name in reachable}
