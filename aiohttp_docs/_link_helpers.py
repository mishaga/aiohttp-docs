"""Helpers for links between operations."""

from collections.abc import Generator
from urllib.parse import unquote

from ._constants import PATH_ITEM_METHODS, PATH_REF_PREFIX
from ._operation_helpers import find_operations, get_path_item_operations
from ._spec_models import Link, OpenApiSpecification, Reference


def validate_operation_ids(spec: OpenApiSpecification) -> None:
    """Raise ValueError if several operations have the same ID."""
    sources: dict[str, list[str]] = {}
    for source, operation in find_operations(spec):
        if operation.operation_id is not None:
            sources.setdefault(operation.operation_id, []).append(source)

    errors = [f"{name} ({', '.join(names)})" for name, names in sources.items() if len(names) > 1]
    if errors:
        msg = f"Duplicated operation IDs: {'; '.join(errors)}"
        raise ValueError(msg)


def validate_links(spec: OpenApiSpecification) -> None:
    """Raise ValueError if links point to operations which don't exist."""
    operation_ids = {operation.operation_id for _, operation in find_operations(spec) if operation.operation_id}
    operation_refs = set(get_operation_refs(spec))
    errors = []

    for source, link in find_links(spec):
        if link.operation_ref is None:
            is_defined = link.operation_id in operation_ids
        else:
            # the rest are URIs, they can't be checked
            is_local = link.operation_ref.startswith(PATH_REF_PREFIX)
            is_defined = not is_local or unquote(link.operation_ref) in operation_refs

        if not is_defined:
            errors.append(f"{source}: {link.operation_ref or link.operation_id}")

    if errors:
        defined = ", ".join(sorted(operation_ids)) or "none"
        msg = f"Links to undefined operations: {'; '.join(errors)}. Defined operation IDs: {defined}"
        raise ValueError(msg)


def find_links(spec: OpenApiSpecification) -> Generator[tuple[str, Link]]:
    """Find all links, each one has a description of its place for error messages."""
    responses = [
        (source, response)
        for source, operation in find_operations(spec)
        for response in (operation.responses or {}).values()
    ]

    if spec.components:
        for name, component_response in (spec.components.responses or {}).items():
            responses.append((f"#/components/responses/{name}", component_response))
        for name, link in (spec.components.links or {}).items():
            yield f"#/components/links/{name}", link

    for source, response in responses:
        if not isinstance(response, Reference):
            for link in response.get("links", {}).values():
                if isinstance(link, Link):
                    yield source, link


def get_operation_refs(spec: OpenApiSpecification) -> Generator[str]:
    """Return JSON pointers to all operations of the paths."""
    for path, path_item in spec.paths.items():
        escaped_path = path.replace("~", "~0").replace("/", "~1")
        for method, _ in get_path_item_operations(path_item):
            field = method.lower() if method in PATH_ITEM_METHODS else f"additionalOperations/{method}"
            yield f"{PATH_REF_PREFIX}{escaped_path}/{field}"
