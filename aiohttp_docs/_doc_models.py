from http import HTTPStatus
from typing import Required, TypedDict

from pydantic import BaseModel

from ._spec_models import SecurityRequirement

type Responses = dict[HTTPStatus | int, Response | type[BaseModel]]


class Response(TypedDict, total=False):
    model: type[BaseModel]
    description: str


class ApiEndpoint(TypedDict, total=False):
    tags: list[str]
    summary: str
    description: str
    deprecated: bool
    security: list[SecurityRequirement]  # overrides the global one, an empty list makes the endpoint public
    path_model: type[BaseModel]
    query_model: type[BaseModel]
    header_model: type[BaseModel]
    cookie_model: type[BaseModel]
    body_model: type[BaseModel]
    response_models: Required[Responses]
