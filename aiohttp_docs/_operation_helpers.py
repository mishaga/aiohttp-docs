"""Helpers for traversing operations of a ready specification."""

from collections.abc import Generator

from ._constants import PATH_ITEM_METHODS
from ._spec_models import OpenApiSpecification, Operation, PathItem, Reference


def get_path_item_operations(path_item: PathItem) -> Generator[tuple[str, Operation]]:
    """Return all operations of the path item with their methods."""
    for method in PATH_ITEM_METHODS:
        operation = getattr(path_item, method.lower())
        if operation:
            yield method, operation

    yield from (path_item.additional_operations or {}).items()


def find_operations(spec: OpenApiSpecification) -> Generator[tuple[str, Operation]]:
    """Find all operations, including callbacks and webhooks. Each one has a description for error messages."""
    for path, path_item in spec.paths.items():
        yield from _find_path_item_operations(path, path_item)

    for name, path_item in (spec.webhooks or {}).items():
        yield from _find_path_item_operations(f"webhook `{name}`", path_item)

    if spec.components:
        for name, callback in (spec.components.callbacks or {}).items():
            for expression, path_item in callback.items():
                yield from _find_path_item_operations(f"{expression} (#/components/callbacks/{name})", path_item)


def _find_path_item_operations(path: str, path_item: PathItem) -> Generator[tuple[str, Operation]]:
    for method, operation in get_path_item_operations(path_item):
        source = f"{method} {path}"
        yield source, operation

        for name, callback in (operation.callbacks or {}).items():
            if not isinstance(callback, Reference):
                for expression, callback_item in callback.items():
                    yield from _find_path_item_operations(
                        f"{expression} (callback `{name}` of {source})",
                        callback_item,
                    )
