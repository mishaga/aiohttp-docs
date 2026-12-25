from string import Template

from aiohttp import web

from ._constants import (
    APP_KEY_SPEC_JSON,
    APP_KEY_SWAGGER_HTML,
    ROUTE_NAME_SPEC_VIEW,
    ROUTE_NAME_SWAGGER_STATIC,
    ROUTE_NAME_SWAGGER_VIEW,
    SWAGGER_UI_DIR_PATH,
)
from ._enums import SwaggerLayout
from ._spec_models import OpenApiSpecification
from ._url_helpers import get_relative_url


def render_json_spec(spec: OpenApiSpecification) -> str:
    """Render OAS (Open API specification) in JSON format."""
    return spec.model_dump_json(exclude_none=True, by_alias=True)


def render_swagger_html(app: web.Application, layout: SwaggerLayout) -> str:
    """Render HTML page with Swagger UI.

    Addresses of the specification and of the static files are relative to the page,
    so it is also shown behind a reverse proxy which adds a prefix to paths of the app.
    """
    index_filename = "index.html"
    index_path = SWAGGER_UI_DIR_PATH / index_filename

    # a dynamic part of the path of the page, if there is one, is its directory like any other
    page_path = app.router[ROUTE_NAME_SWAGGER_VIEW].canonical
    spec_url = app.router[ROUTE_NAME_SPEC_VIEW].url_for()
    index_url = app.router[ROUTE_NAME_SWAGGER_STATIC].url_for(filename=index_filename)

    return Template(index_path.read_text(encoding="utf-8")).substitute(
        path=get_relative_url(spec_url.raw_path, page_path=page_path),
        static=get_relative_url(index_url.raw_path, page_path=page_path).removesuffix(f"/{index_filename}"),
        layout=layout.value,
    )


async def json_spec_view(request: web.Request) -> web.Response:
    """Open API specification view."""
    return web.json_response(text=request.app[APP_KEY_SPEC_JSON])


async def swagger_view(request: web.Request) -> web.Response:
    """Swagger UI view."""
    return web.Response(
        text=request.app[APP_KEY_SWAGGER_HTML],
        content_type="text/html",
    )
