"""OpenAPI specification models.

https://github.com/OAI/OpenAPI-Specification/blob/main/versions/3.2.0.md

https://editor-next.swagger.io
"""

from typing import Any

from pydantic import BaseModel, Field

from ._enums import ParameterType, SecuritySchemeIn, SecuritySchemeType


class Licence(BaseModel):
    name: str
    identifier: str | None = None
    url: str | None = None


class Contact(BaseModel):
    name: str | None = None
    url: str | None = None
    email: str | None = None


class Info(BaseModel):
    title: str
    version: str
    summary: str | None = None
    description: str | None = None
    terms_of_service: str | None = Field(default=None, serialization_alias="termsOfService")
    contact: Contact | None = None
    licence: Licence | None = None


class ServerVariable(BaseModel):
    enum: list[str] | None = None
    default: str | None = None
    description: str | None = None


class Server(BaseModel):
    url: str
    description: str | None = None
    variables: dict[str, ServerVariable] | None = None


class Example(BaseModel):
    summary: str | None = None
    description: str | None = None
    value: Any = None
    external_value: Any = Field(default=None, serialization_alias="externalValue")


class Parameter(BaseModel):
    name: str
    location: ParameterType = Field(serialization_alias="in")
    required: bool
    description: str | None = None
    deprecated: bool | None = None
    examples: dict[str, Example] | None = None
    schema: dict | None = None


class SecurityScheme(BaseModel):
    type: SecuritySchemeType
    description: str | None = None
    name: str | None = None
    location: SecuritySchemeIn | None = Field(default=None, serialization_alias="in")
    scheme: str | None = None
    bearer_format: str | None = Field(default=None, serialization_alias="bearerFormat")
    open_id_connect_url: str | None = Field(default=None, serialization_alias="openIdConnectUrl")


type SecurityRequirement = dict[str, list[str]]


class Operation(BaseModel):
    tags: list[str] | None = None
    summary: str | None = None
    description: str | None = None
    deprecated: bool | None = None
    parameters: list[Parameter] | None = None
    request_body: dict | None = Field(default=None, serialization_alias="requestBody")
    responses: dict[str, dict] | None = None


class PathItem(BaseModel):
    get: Operation | None = None
    put: Operation | None = None
    post: Operation | None = None
    delete: Operation | None = None
    options: Operation | None = None
    head: Operation | None = None
    patch: Operation | None = None
    trace: Operation | None = None


class Components(BaseModel):
    schemas: dict[str, dict] | None = None
    responses: dict[str, dict] | None = None
    parameters: dict[str, dict] | None = None
    examples: dict[str, dict] | None = None
    request_bodies: dict[str, dict] | None = Field(default=None, serialization_alias="requestBodies")
    headers: dict[str, dict] | None = None
    security_schemes: dict[str, SecurityScheme] | None = Field(default=None, serialization_alias="securitySchemes")
    links: dict[str, dict] | None = None
    callbacks: dict[str, dict] | None = None
    path_items: dict[str, dict] | None = Field(default=None, serialization_alias="pathItems")


class OpenApiSpecification(BaseModel):
    openapi: str
    info: Info
    paths: dict[str, PathItem]
    servers: list[Server] | None = None
    components: Components | None = None
    security: list[SecurityRequirement] | None = None
