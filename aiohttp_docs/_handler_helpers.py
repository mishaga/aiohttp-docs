"""Helpers for handlers of `TypedView`."""

import inspect
from collections.abc import Callable, Generator
from http import HTTPStatus
from typing import Any, Literal, TypeIs, get_args, get_origin, get_type_hints

from pydantic import BaseModel

from ._annotation_helpers import flatten_annotation
from ._enums import HandlerArgument


def get_argument_models(handler: Callable[..., Any], /) -> dict[HandlerArgument, type[BaseModel]]:
    """Return models of the arguments which the handler asks for.

    Raises TypeError if the handler has an argument which can't be taken from a request.
    """
    _, *parameters = inspect.signature(handler).parameters.values()  # the first one is `self`
    annotations = get_type_hints(handler)
    models: dict[HandlerArgument, type[BaseModel]] = {}

    for parameter in parameters:
        source = f"Argument `{parameter.name}` of {handler.__qualname__}()"

        if parameter.name not in HandlerArgument:
            msg = f"{source} is unknown. Allowed arguments: {', '.join(HandlerArgument)}"
            raise TypeError(msg)

        if parameter.kind not in {parameter.POSITIONAL_OR_KEYWORD, parameter.KEYWORD_ONLY}:
            msg = f"{source} must accept a keyword"
            raise TypeError(msg)

        model = annotations.get(parameter.name)
        if not is_model(model):
            msg = f"{source} must be annotated with a Pydantic model"
            raise TypeError(msg)

        models[HandlerArgument(parameter.name)] = model

    # the order of validation doesn't depend on the order of arguments
    return {argument: models[argument] for argument in HandlerArgument if argument in models}


def get_response_models(handler: Callable[..., Any], /) -> dict[int, list[type[BaseModel]]]:
    """Return models which the handler returns according to its annotation, grouped by statuses.

    `Model` is a response with the status 200, `tuple[Model, Literal[status]]` is a response with the given one.
    Other types (e.g. `web.Response`) are skipped, as nothing is known about their statuses and content.
    """
    models: dict[int, list[type[BaseModel]]] = {}

    for annotation in flatten_annotation(get_type_hints(handler).get("return")):
        for status, model in _get_annotated_responses(annotation):
            status_models = models.setdefault(status, [])
            if model not in status_models:
                status_models.append(model)

    return models


def _get_annotated_responses(annotation: Any, /) -> Generator[tuple[int, type[BaseModel]]]:  # noqa: ANN401
    if is_model(annotation):
        yield HTTPStatus.OK.value, annotation

    elif get_origin(annotation) is tuple and len(args := get_args(annotation)) == 2:  # noqa: PLR2004
        models = [item for item in flatten_annotation(args[0]) if is_model(item)]
        literals = [item for item in flatten_annotation(args[1]) if get_origin(item) is Literal]
        statuses = [status for literal in literals for status in get_args(literal) if isinstance(status, int)]
        yield from ((int(status), model) for status in statuses for model in models)


def is_model(annotation: Any, /) -> TypeIs[type[BaseModel]]:  # noqa: ANN401
    """Check if the annotation is a Pydantic model."""
    # `BaseModel` itself can't be instantiated and has no schema
    return inspect.isclass(annotation) and issubclass(annotation, BaseModel) and annotation is not BaseModel
