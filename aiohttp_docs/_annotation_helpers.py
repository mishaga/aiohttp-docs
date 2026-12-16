"""Helpers for annotations."""

from collections.abc import Generator
from types import UnionType
from typing import Annotated, Any, TypeAliasType, TypeVar, Union, get_args, get_origin


def flatten_annotation(annotation: Any, /) -> Generator[Any]:  # noqa: ANN401
    """Yield members of a union, type aliases and `Annotated` are replaced with the types they contain."""
    origin = get_origin(annotation) or annotation

    if isinstance(origin, TypeAliasType):
        yield from flatten_annotation(get_alias_value(origin, get_args(annotation)))
    elif origin is Annotated:
        yield from flatten_annotation(get_args(annotation)[0])
    elif origin in {Union, UnionType}:
        for item in get_args(annotation):
            yield from flatten_annotation(item)
    else:
        yield annotation


def get_alias_value(alias: TypeAliasType, args: tuple[Any, ...], /) -> Any:  # noqa: ANN401
    """Return the type which the alias stands for: `tuple[User, int]` for `Pair[User]`, if it is `tuple[T, int]`."""
    value = alias.__value__
    types = dict(zip(alias.__type_params__, args, strict=False))  # parameters with defaults may be omitted

    if isinstance(value, TypeVar):
        return types.get(value, value)

    # the order of parameters in the value may differ from the order in the alias
    parameters = getattr(value, "__parameters__", ()) if types else ()
    return value[tuple(types.get(parameter, parameter) for parameter in parameters)] if parameters else value
