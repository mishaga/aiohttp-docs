"""OpenAPI specification models.

https://github.com/OAI/OpenAPI-Specification/blob/main/versions/3.2.1.md

https://editor-next.swagger.io
"""

from typing import Any, Self

from pydantic import Field, SerializerFunctionWrapHandler, model_serializer, model_validator

from ._constants import SECURITY_SCHEME_REQUIRED_FIELDS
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


class ExternalDocumentation(SpecBaseModel):
    url: str
    description: str | None = None


class Tag(SpecBaseModel):
    name: str
    summary: str | None = None
    description: str | None = None
    external_docs: ExternalDocumentation | None = Field(default=None, serialization_alias="externalDocs")
    parent: str | None = None
    kind: str | None = None


class Reference(SpecBaseModel):
    """Reference to a component, e.g. `#/components/responses/NotFound`."""

    ref: str = Field(serialization_alias="$ref")
    summary: str | None = None
    description: str | None = None


class Example(SpecBaseModel):
    summary: str | None = None
    description: str | None = None
    value: Any = None
    external_value: Any = Field(default=None, serialization_alias="externalValue")

    @model_serializer(mode="wrap")
    def keep_null_value(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """Fields with None are not rendered, but `null` is a valid value of an example if it is set explicitly."""
        data: dict[str, Any] = handler(self)
        if self.value is None and self.external_value is None and "value" in self.model_fields_set:
            data["value"] = None
        return data


class Parameter(SpecBaseModel):
    name: str
    location: ParameterType = Field(serialization_alias="in")
    required: bool
    description: str | None = None
    deprecated: bool | None = None
    examples: dict[str, Example | Reference] | None = None
    schema_: dict[str, Any] | None = Field(default=None, serialization_alias="schema")


class Header(SpecBaseModel):
    description: str | None = None
    required: bool | None = None
    deprecated: bool | None = None
    examples: dict[str, Example | Reference] | None = None
    schema_: dict[str, Any] | None = Field(default=None, serialization_alias="schema")


class Link(SpecBaseModel):
    """Link to another operation, its values may be runtime expressions, e.g. `$response.body#/id`."""

    operation_id: str | None = Field(default=None, serialization_alias="operationId")
    operation_ref: str | None = Field(default=None, serialization_alias="operationRef")
    parameters: dict[str, Any] | None = None
    request_body: Any = Field(default=None, serialization_alias="requestBody")
    description: str | None = None
    server: Server | None = None

    @model_validator(mode="after")
    def check_operation(self) -> Self:
        """A link points to exactly one operation."""
        if (self.operation_id is None) == (self.operation_ref is None):
            msg = "Link requires either operation_id or operation_ref"
            raise ValueError(msg)
        return self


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

    @model_validator(mode="after")
    def check_required_fields(self) -> Self:
        """Each type of a scheme has its own required fields."""
        missing = [field for field in SECURITY_SCHEME_REQUIRED_FIELDS[self.type] if getattr(self, field) is None]
        if missing:
            msg = f"Security scheme of type `{self.type}` requires: {', '.join(missing)}"
            raise ValueError(msg)
        return self


type SecurityRequirement = dict[str, list[str]]


class Operation(SpecBaseModel):
    tags: list[str] | None = None
    summary: str | None = None
    description: str | None = None
    external_docs: ExternalDocumentation | None = Field(default=None, serialization_alias="externalDocs")
    operation_id: str | None = Field(default=None, serialization_alias="operationId")
    deprecated: bool | None = None
    parameters: list[Parameter | Reference] | None = None
    request_body: dict[str, Any] | Reference | None = Field(default=None, serialization_alias="requestBody")
    responses: dict[str, dict[str, Any] | Reference] | None = None
    callbacks: dict[str, dict[str, "PathItem"] | Reference] | None = None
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


class SpecComponents(SpecBaseModel):
    """Components as they appear in the specification, users describe them with `Components`."""

    schemas: dict[str, dict[str, Any]] | None = None
    responses: dict[str, dict[str, Any]] | None = None
    parameters: dict[str, Parameter] | None = None
    examples: dict[str, Example] | None = None
    request_bodies: dict[str, dict[str, Any]] | None = Field(default=None, serialization_alias="requestBodies")
    headers: dict[str, Header] | None = None
    links: dict[str, Link] | None = None
    callbacks: dict[str, dict[str, PathItem]] | None = None
    security_schemes: dict[str, SecurityScheme] | None = Field(default=None, serialization_alias="securitySchemes")


class OpenApiSpecification(SpecBaseModel):
    openapi: str
    info: Info
    paths: dict[str, PathItem]
    webhooks: dict[str, PathItem] | None = None
    servers: list[Server] | None = None
    components: SpecComponents | None = None
    security: list[SecurityRequirement] | None = None
    tags: list[Tag] | None = None
    external_docs: ExternalDocumentation | None = Field(default=None, serialization_alias="externalDocs")
