"""OpenAPI specification models.

https://github.com/OAI/OpenAPI-Specification/blob/main/versions/3.2.0.md

https://editor-next.swagger.io
"""

from typing import Any

from pydantic import Field

from ._enums import ParameterType, SecuritySchemeIn, SecuritySchemeType
from ._spec_base_model import SpecBaseModel


class Licence(SpecBaseModel):
    name: str
    identifier: str | None = None
    url: str | None = None


class Contact(SpecBaseModel):
    name: str | None = None
    url: str | None = None
    email: str | None = None


class Info(SpecBaseModel):
    title: str
    version: str
    summary: str | None = None
    description: str | None = None
    terms_of_service: str | None = Field(default=None, serialization_alias="termsOfService")
    contact: Contact | None = None
    licence: Licence | None = Field(default=None, serialization_alias="license")


class ServerVariable(SpecBaseModel):
    enum: list[str] | None = None
    default: str
    description: str | None = None


class Server(SpecBaseModel):
    url: str
    description: str | None = None
    variables: dict[str, ServerVariable] | None = None


class Example(SpecBaseModel):
    summary: str | None = None
    description: str | None = None
    value: Any = None
    external_value: Any = Field(default=None, serialization_alias="externalValue")


class Parameter(SpecBaseModel):
    name: str
    location: ParameterType = Field(serialization_alias="in")
    required: bool
    description: str | None = None
    deprecated: bool | None = None
    examples: dict[str, Example] | None = None
    schema_: dict | None = Field(default=None, serialization_alias="schema")


class OAuthImplicitFlow(SpecBaseModel):
    authorization_url: str = Field(serialization_alias="authorizationUrl")
    refresh_url: str | None = Field(default=None, serialization_alias="refreshUrl")
    scopes: dict[str, str] = Field(default_factory=dict)


class OAuthPasswordFlow(SpecBaseModel):
    token_url: str = Field(serialization_alias="tokenUrl")
    refresh_url: str | None = Field(default=None, serialization_alias="refreshUrl")
    scopes: dict[str, str] = Field(default_factory=dict)


class OAuthClientCredentialsFlow(SpecBaseModel):
    token_url: str = Field(serialization_alias="tokenUrl")
    refresh_url: str | None = Field(default=None, serialization_alias="refreshUrl")
    scopes: dict[str, str] = Field(default_factory=dict)


class OAuthAuthorizationCodeFlow(SpecBaseModel):
    authorization_url: str = Field(serialization_alias="authorizationUrl")
    token_url: str = Field(serialization_alias="tokenUrl")
    refresh_url: str | None = Field(default=None, serialization_alias="refreshUrl")
    scopes: dict[str, str] = Field(default_factory=dict)


class OAuthDeviceAuthorizationFlow(SpecBaseModel):
    device_authorization_url: str = Field(serialization_alias="deviceAuthorizationUrl")
    token_url: str = Field(serialization_alias="tokenUrl")
    refresh_url: str | None = Field(default=None, serialization_alias="refreshUrl")
    scopes: dict[str, str] = Field(default_factory=dict)


class OAuthFlows(SpecBaseModel):
    implicit: OAuthImplicitFlow | None = None
    password: OAuthPasswordFlow | None = None
    client_credentials: OAuthClientCredentialsFlow | None = Field(
        default=None,
        serialization_alias="clientCredentials",
    )
    authorization_code: OAuthAuthorizationCodeFlow | None = Field(
        default=None,
        serialization_alias="authorizationCode",
    )
    device_authorization: OAuthDeviceAuthorizationFlow | None = Field(
        default=None,
        serialization_alias="deviceAuthorization",
    )


class SecurityScheme(SpecBaseModel):
    type: SecuritySchemeType
    description: str | None = None
    name: str | None = None
    location: SecuritySchemeIn | None = Field(default=None, serialization_alias="in")
    scheme: str | None = None
    bearer_format: str | None = Field(default=None, serialization_alias="bearerFormat")
    flows: OAuthFlows | None = None
    open_id_connect_url: str | None = Field(default=None, serialization_alias="openIdConnectUrl")
    oauth2_metadata_url: str | None = Field(default=None, serialization_alias="oauth2MetadataUrl")


type SecurityRequirement = dict[str, list[str]]


class Operation(SpecBaseModel):
    tags: list[str] | None = None
    summary: str | None = None
    description: str | None = None
    deprecated: bool | None = None
    parameters: list[Parameter] | None = None
    request_body: dict | None = Field(default=None, serialization_alias="requestBody")
    responses: dict[str, dict] | None = None
    security: list[SecurityRequirement] | None = None


class PathItem(SpecBaseModel):
    get: Operation | None = None
    put: Operation | None = None
    post: Operation | None = None
    delete: Operation | None = None
    options: Operation | None = None
    head: Operation | None = None
    patch: Operation | None = None
    trace: Operation | None = None
    query: Operation | None = None
    additional_operations: dict[str, Operation] | None = Field(default=None, serialization_alias="additionalOperations")


class Components(SpecBaseModel):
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


class OpenApiSpecification(SpecBaseModel):
    openapi: str
    info: Info
    paths: dict[str, PathItem]
    servers: list[Server] | None = None
    components: Components | None = None
    security: list[SecurityRequirement] | None = None
