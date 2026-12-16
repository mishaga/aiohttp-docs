from http import HTTPMethod, HTTPStatus
from typing import Annotated, Required, TypedDict

from pydantic import BaseModel, StringConstraints

from ._spec_base_model import SpecBaseModel
from ._spec_models import ExternalDocumentation, Header, Link, Parameter, Reference, SecurityRequirement

type Responses = dict[HTTPStatus | int, Response | Reference | type[BaseModel]]

# Methods are case-insensitive, as in aiohttp
type Method = Annotated[str, StringConstraints(to_upper=True)]


class Response(TypedDict, total=False):
    model: type[BaseModel]
    description: str
    headers: dict[str, Header | Reference]
    links: dict[str, Link | Reference]


class RequestBody(TypedDict, total=False):
    model: Required[type[BaseModel]]
    description: str
    required: bool  # True by default


class ApiEndpoint(TypedDict, total=False):
    tags: list[str]
    summary: str
    description: str
    external_docs: ExternalDocumentation
    operation_id: str  # must be unique, `Link` refers to it
    deprecated: bool
    security: list[SecurityRequirement]  # overrides the global one, an empty list makes the endpoint public
    path_model: type[BaseModel]
    query_model: type[BaseModel]
    header_model: type[BaseModel]
    cookie_model: type[BaseModel]
    parameters: list[Parameter | Reference]  # added to the ones described by the models
    body_model: type[BaseModel] | Reference
    response_models: Responses
    callbacks: dict[str, "Callback | Reference"]


class Callback(SpecBaseModel):
    """Request which the server sends as a result of a request to an endpoint."""

    url: str  # usually with a runtime expression, e.g. `{$request.body#/callback_url}`
    endpoint: ApiEndpoint
    method: Method = HTTPMethod.POST.value


class Webhook(SpecBaseModel):
    """Request which the server sends on its own."""

    name: str
    endpoint: ApiEndpoint
    method: Method = HTTPMethod.POST.value
