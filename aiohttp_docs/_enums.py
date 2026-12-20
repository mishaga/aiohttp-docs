from enum import StrEnum


class SwaggerLayout(StrEnum):
    BASE = "BaseLayout"
    STANDALONE = "StandaloneLayout"


class ParameterType(StrEnum):
    PATH = "path"
    QUERY = "query"
    HEADER = "header"
    COOKIE = "cookie"


class HandlerArgument(StrEnum):
    """Arguments which `TypedView` can pass to a handler, in the order they are validated."""

    PATH = "path"
    QUERY = "query"
    HEADER = "header"
    COOKIE = "cookie"
    BODY = "body"


class ComponentSection(StrEnum):
    """Sections of the Components Object which can be referred to."""

    SCHEMAS = "schemas"  # only from other schemas, the rest are referred to with `Reference`
    RESPONSES = "responses"
    PARAMETERS = "parameters"
    EXAMPLES = "examples"
    REQUEST_BODIES = "requestBodies"
    HEADERS = "headers"
    LINKS = "links"
    CALLBACKS = "callbacks"


class SecuritySchemeIn(StrEnum):
    QUERY = "query"
    HEADER = "header"
    COOKIE = "cookie"


class SecuritySchemeType(StrEnum):
    API_KEY = "apiKey"
    HTTP = "http"
    MUTUAL_TLS = "mutualTLS"
    OAUTH2 = "oauth2"
    OPEN_ID_CONNECT = "openIdConnect"
