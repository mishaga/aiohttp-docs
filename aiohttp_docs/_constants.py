from pathlib import Path
from typing import Final

from aiohttp import web

OPENAPI_SPEC_VERSION: Final[str] = "3.2.0"

DOCS_ATTR_NAME: Final[str] = "_openapi_docs"

SCHEMA_REF_PREFIX: Final[str] = "#/components/schemas/"
COMPONENT_NAME_PATTERN: Final[str] = r"[a-zA-Z0-9._-]+"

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
