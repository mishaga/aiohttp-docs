"""Helpers for tags."""

from collections import Counter

from ._spec_models import Tag


def validate_tags(tags: list[Tag]) -> None:
    """Raise ValueError if names of tags are not unique, or their parents are not defined or form a cycle."""
    duplicates = [name for name, count in Counter(tag.name for tag in tags).items() if count > 1]
    if duplicates:
        msg = f"Duplicated tags: {', '.join(duplicates)}"
        raise ValueError(msg)

    parents = {tag.name: tag.parent for tag in tags}
    undefined = [
        f"{name}: {parent}" for name, parent in parents.items() if parent is not None and parent not in parents
    ]
    if undefined:
        msg = f"Undefined parents of tags: {'; '.join(undefined)}"
        raise ValueError(msg)

    for tag in tags:
        visited: set[str] = set()
        name: str | None = tag.name
        while name is not None:
            if name in visited:
                msg = f"Tag is a parent of itself: {name}"
                raise ValueError(msg)
            visited.add(name)
            name = parents[name]
