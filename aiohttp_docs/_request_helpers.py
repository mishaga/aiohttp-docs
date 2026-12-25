"""Helpers which read data from a request and validate it."""

import json
from collections.abc import Collection, Mapping
from enum import Enum
from functools import cache
from typing import Any, get_origin

from aiohttp import web
from pydantic import BaseModel, RootModel, ValidationError
from pydantic.fields import FieldInfo

from ._annotation_helpers import flatten_annotation, has_json
from ._constants import JSON_CONTENT_TYPE, JSON_CONTENT_TYPE_PREFIX, JSON_CONTENT_TYPE_SUFFIX
from ._enums import HandlerArgument
from ._exceptions import InvalidRequestError
from ._parameter_helpers import get_field_names


async def parse_argument(
    request: web.Request,
    argument: HandlerArgument,
    model_class: type[BaseModel],
) -> BaseModel:
    """Read an argument of a handler from the request.

    Raises InvalidRequestError if the data is invalid.
    """
    try:
        match argument:
            case HandlerArgument.PATH:
                return model_class.model_validate(dict(request.match_info))
            case HandlerArgument.QUERY:
                return model_class.model_validate(get_query_data(request, model_class=model_class))
            case HandlerArgument.HEADER:
                return model_class.model_validate(get_header_data(request, model_class=model_class))
            case HandlerArgument.COOKIE:
                return model_class.model_validate(dict(request.cookies))
            case HandlerArgument.BODY:
                return model_class.model_validate_json(await read_json_body(request))
    except ValidationError as e:
        raise InvalidRequestError(argument=argument, validation_error=e, text=render_errors(e, argument)) from e


async def read_json_body(request: web.Request, /) -> bytes:
    """Read a body of the request.

    Raises HTTPUnsupportedMediaType if the request has a body, and it is not declared as JSON.
    A page of another site can make a browser send a body of a form (`text/plain`, etc.) or a body without
    a type, together with cookies of a user. It can't send `application/json` without a permission (CORS),
    so the bodies of other types are rejected, otherwise such a request would be handled (CSRF).
    A request without a body is passed on, the validation reports it as an invalid one.
    """
    if request.can_read_body and not is_json_content_type(request.content_type):
        raise web.HTTPUnsupportedMediaType(text=f"Content-Type of the request must be {JSON_CONTENT_TYPE}")
    return await request.read()


def is_json_content_type(content_type: str, /) -> bool:
    """Check if the media type is JSON: `application/json` or the one with the `+json` suffix."""
    return content_type == JSON_CONTENT_TYPE or (
        content_type.startswith(JSON_CONTENT_TYPE_PREFIX) and content_type.endswith(JSON_CONTENT_TYPE_SUFFIX)
    )


def render_errors(
    error: ValidationError,
    argument: HandlerArgument,
) -> str:
    """Render validation errors in JSON format, it is described by `ValidationErrorResponse`.

    Input values are not included, because there may be secrets in them.
    """
    errors = error.errors(include_url=False, include_context=False, include_input=False)
    return json.dumps({"errors": [{**item, "loc": [argument, *item["loc"]]} for item in errors]})


def get_query_data(
    request: web.Request,
    /,
    *,
    model_class: type[BaseModel],
) -> dict[str, str | list[str]]:
    """Return query parameters, the repeated ones (`?id=1&id=2`) are collected for fields which accept many values."""
    data: dict[str, str | list[str]] = dict(request.query)

    for name, is_collection in get_request_names(model_class).items():
        if is_collection and name in request.query:
            data[name] = request.query.getall(name)

    return data


def get_header_data(
    request: web.Request,
    /,
    *,
    model_class: type[BaseModel],
) -> dict[str, str | list[str]]:
    """Return headers described in the model.

    Names of headers are case-insensitive, so they are returned as they are written in the model.
    The other headers are skipped, as clients and proxies always add their own ones.
    """
    data: dict[str, str | list[str]] = {}

    for name, is_collection in get_request_names(model_class).items():
        if name not in request.headers:
            continue

        if is_collection:
            # `X-Id: 1, 2` is the same as two `X-Id` headers
            items = ",".join(request.headers.getall(name)).split(",")
            data[name] = [item.strip() for item in items if item.strip()]
        else:
            data[name] = request.headers[name]

    return data


@cache
def get_request_names(model_class: type[BaseModel], /) -> dict[str, bool]:
    """Return names by which fields are read from a request, and whether these fields accept many values."""
    model_class.model_rebuild()  # resolves forward references, does nothing if there are none
    names: dict[str, bool] = {}

    for field_name, field_info in model_class.model_fields.items():
        names |= dict.fromkeys(get_field_names(model_class, field_name), is_collection_field(field_info))

    return names


def is_collection_field(field_info: FieldInfo, /) -> bool:
    """Check if the field is a list, a set, etc., or a union with them."""
    if has_json(field_info.metadata):
        return False
    return any(is_collection_type(item) for item in flatten_annotation(field_info.annotation))


def is_collection_type(annotation: Any, /) -> bool:  # noqa: ANN401
    """Check if the type is a collection, or a `RootModel` with a collection inside.

    `Flag` has methods of a collection, but it is read from one value, as any other enum.
    """
    origin = get_origin(annotation) or annotation
    if not isinstance(origin, type):
        return False
    if issubclass(origin, RootModel):
        return is_collection_field(origin.model_fields["root"])
    return issubclass(origin, Collection) and not issubclass(origin, (str, bytes, bytearray, Mapping, Enum))
