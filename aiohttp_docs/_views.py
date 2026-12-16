from string import Template

from aiohttp import web

from ._constants import (
    APP_KEY_SPEC_JSON,
    APP_KEY_SWAGGER_HTML,
    ROUTE_NAME_SPEC_VIEW,
    ROUTE_NAME_SWAGGER_STATIC,
    SWAGGER_UI_DIR_PATH,
)
from ._enums import SwaggerLayout
from ._spec_models import OpenApiSpecification


def render_json_spec(spec: OpenApiSpecification) -> str:
    """Render OAS (Open API specification) in JSON format."""
    return spec.model_dump_json(exclude_none=True, by_alias=True)


def render_swagger_html(app: web.Application, layout: SwaggerLayout) -> str:
    """Render HTML page with Swagger UI."""
    index_filename = "index.html"
    index_path = SWAGGER_UI_DIR_PATH / index_filename

    spec_url = app.router[ROUTE_NAME_SPEC_VIEW].url_for()
    static_url = app.router[ROUTE_NAME_SWAGGER_STATIC].url_for(filename=index_filename)

    return Template(index_path.read_text(encoding="utf-8")).substitute(
        path=str(spec_url),
        static=static_url.parent,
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
