"""Helpers for traversing generated JSON schemas."""

from collections.abc import Generator
from typing import Any

from ._constants import SCHEMA_REF_PREFIX


def find_schema_names(obj: Any) -> Generator[str]:  # noqa: ANN401
    """Recursively find names of all component schemas referenced from the object."""
    if isinstance(obj, dict):
        ref = obj.get("$ref")
        if isinstance(ref, str) and ref.startswith(SCHEMA_REF_PREFIX):
            yield ref.removeprefix(SCHEMA_REF_PREFIX)
        for value in obj.values():
            yield from find_schema_names(value)

    elif isinstance(obj, list):
        for item in obj:
            yield from find_schema_names(item)


def filter_reachable_schemas(roots: list[dict], definitions: dict[str, dict]) -> dict[str, dict]:
    """Return only definitions which are referenced (directly or not) from the root schemas."""
    reachable: set[str] = set()
    queue = list(find_schema_names(roots))

    while queue:
        name = queue.pop()
        if name in definitions and name not in reachable:
            reachable.add(name)
            queue.extend(find_schema_names(definitions[name]))

    return {name: schema for name, schema in definitions.items() if name in reachable}
