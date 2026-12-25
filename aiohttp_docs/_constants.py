from pathlib import Path
from typing import Final

from aiohttp import web

from ._enums import SecuritySchemeType

OPENAPI_SPEC_VERSION: Final[str] = "3.2.1"

DOCS_ATTR_NAME: Final[str] = "_openapi_docs"

# Fields of `@docs()` which accept only models, `body_model` may also be a reference
PARAMETER_MODEL_FIELDS: Final[tuple[str, ...]] = ("path_model", "query_model", "header_model", "cookie_model")

# Fields of `@docs()` which hold several values, one value instead of them is a mistake: `tags="Users"`
LIST_FIELDS: Final[tuple[str, ...]] = ("tags", "security", "parameters")
DICT_FIELDS: Final[tuple[str, ...]] = ("response_models", "callbacks")

# A body of a request is read only if it has this media type, or the one with the suffix: `application/problem+json`
JSON_CONTENT_TYPE: Final[str] = "application/json"
JSON_CONTENT_TYPE_PREFIX: Final[str] = "application/"
JSON_CONTENT_TYPE_SUFFIX: Final[str] = "+json"

# A dict in `examples` of a Pydantic field is an Example Object only if it has one of them, otherwise it is a value
EXAMPLE_VALUE_FIELDS: Final[frozenset[str]] = frozenset({"value", "external_value"})

SCHEMA_REF_PREFIX: Final[str] = "#/components/schemas/"
PATH_REF_PREFIX: Final[str] = "#/paths/"
# JSON Schema keywords with arbitrary data, `$ref` in it is not a reference
SCHEMA_DATA_KEYWORDS: Final[frozenset[str]] = frozenset({"const", "default", "enum", "example", "examples"})

# JSON Schema keywords whose keys are names given by a user, and not keywords
SCHEMA_MAPPING_KEYWORDS: Final[frozenset[str]] = frozenset(
    {"$defs", "dependentSchemas", "patternProperties", "properties"},
)

# Path of an aiohttp resource without regular expressions, e.g. `/users/{user_id}`
PATH_PARAMETER_PATTERN: Final[str] = r"\{([^{}]+)\}"

COMPONENT_NAME_PATTERN: Final[str] = r"[a-zA-Z0-9._-]+"

# A component of this specification, or a bare name, which is a mistake. The rest are URIs, they can't be checked
LOCAL_REFERENCE_PATTERN: Final[str] = r"#/components/[^/]+/[^/]+|[^#/.]+"

SECURITY_SCHEME_REQUIRED_FIELDS: Final[dict[SecuritySchemeType, tuple[str, ...]]] = {
    SecuritySchemeType.API_KEY: ("name", "location"),
    SecuritySchemeType.HTTP: ("scheme",),
    SecuritySchemeType.MUTUAL_TLS: (),
    SecuritySchemeType.OAUTH2: ("flows",),
    SecuritySchemeType.OPEN_ID_CONNECT: ("open_id_connect_url",),
}

# Methods which have their own field in the Path Item Object, the rest goes to `additionalOperations`
PATH_ITEM_METHODS: Final[tuple[str, ...]] = (
    "GET",
    "PUT",
    "POST",
    "DELETE",
    "OPTIONS",
    "HEAD",
    "PATCH",
    "TRACE",
    "QUERY",
)

SWAGGER_UI_DIR_PATH = Path(__file__).parent / "swagger"
SWAGGER_UI_VERSION_FILE_PATH = SWAGGER_UI_DIR_PATH / "VERSION"

ROUTE_NAME_SPEC_VIEW: Final[str] = "docs.openapi.spec"
ROUTE_NAME_SWAGGER_VIEW: Final[str] = "docs.swagger.ui"
ROUTE_NAME_SWAGGER_STATIC: Final[str] = "docs.swagger.static"

APP_KEY_SPEC_JSON: Final[web.AppKey[str]] = web.AppKey("docs_spec_json", str)
APP_KEY_SWAGGER_HTML: Final[web.AppKey[str]] = web.AppKey("docs_swagger_html", str)
