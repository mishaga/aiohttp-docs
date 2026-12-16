"""Helpers for annotations."""

from collections.abc import Generator, Iterable
from types import UnionType
from typing import Annotated, Any, TypeAliasType, TypeVar, Union, get_args, get_origin

from pydantic import Json


def flatten_annotation(annotation: Any, /) -> Generator[Any]:  # noqa: ANN401
    """Yield members of a union, type aliases and `Annotated` are replaced with the types they contain.

    `Json[...]` is yielded as `Json`: it is a string, whatever it contains.
    """
    origin = get_origin(annotation) or annotation

    if isinstance(origin, TypeAliasType):
        yield from flatten_annotation(get_alias_value(origin, get_args(annotation)))
    elif origin is Annotated:
        item, *metadata = get_args(annotation)
        yield from (Json,) if has_json(metadata) else flatten_annotation(item)
    elif origin in {Union, UnionType}:
        for item in get_args(annotation):
            yield from flatten_annotation(item)
    else:
        yield annotation


def has_json(metadata: Iterable[Any], /) -> bool:
    """Check if the metadata of `Annotated` or of a field belongs to `Json[...]`."""
    return any(isinstance(item, Json) for item in metadata)  # type: ignore[misc]


def get_alias_value(alias: TypeAliasType, args: tuple[Any, ...], /) -> Any:  # noqa: ANN401
    """Return the type which the alias stands for: `tuple[User, int]` for `Pair[User]`, if it is `tuple[T, int]`."""
    value = alias.__value__
    types = dict(zip(alias.__type_params__, args, strict=False))  # parameters with defaults may be omitted

    if isinstance(value, TypeVar):
        return types.get(value, value)

    # the order of parameters in the value may differ from the order in the alias
    parameters = getattr(value, "__parameters__", ()) if types else ()
    return value[tuple(types.get(parameter, parameter) for parameter in parameters)] if parameters else value
