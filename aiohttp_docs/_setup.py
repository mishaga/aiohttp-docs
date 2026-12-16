from aiohttp import web

from ._component_models import Components
from ._constants import (
    APP_KEY_SPEC_JSON,
    APP_KEY_SWAGGER_HTML,
    ROUTE_NAME_SPEC_VIEW,
    ROUTE_NAME_SWAGGER_STATIC,
    ROUTE_NAME_SWAGGER_VIEW,
    SWAGGER_UI_DIR_PATH,
)
from ._doc_models import Webhook
from ._enums import SwaggerLayout
from ._spec_builder import build_openapi_spec
from ._spec_models import ExternalDocumentation, Info, SecurityRequirement, SecurityScheme, Server, Tag
from ._views import json_spec_view, render_json_spec, render_swagger_html, swagger_view


def setup_docs(  # noqa: PLR0913
    app: web.Application,
    *,
    info: Info,
    servers: list[Server] | None = None,
    security_schemes: dict[str, SecurityScheme] | None = None,
    security: list[SecurityRequirement] | None = None,
    tags: list[Tag] | None = None,
    external_docs: ExternalDocumentation | None = None,
    components: Components | None = None,
    webhooks: list[Webhook] | None = None,
    spec_url_path: str = "/api/openapi.json",
    swagger_url_path: str = "/api/docs",
    static_url_path: str = "/static/swagger",
    layout: SwaggerLayout = SwaggerLayout.BASE,
    enabled: bool = True,
) -> None:
    """Add docs to a web app.

    The specification is built on application startup, when all routes and their prefixes are known.
    So routes can be added before or after this call, and the app itself can be a subapp.
    """
    if not enabled:
        return

    async def build_docs(app: web.Application) -> None:
        spec = build_openapi_spec(
            app=app,
            info=info,
            servers=servers,
            security_schemes=security_schemes,
            security=security,
            tags=tags,
            external_docs=external_docs,
            components=components,
            webhooks=webhooks,
        )
        app[APP_KEY_SPEC_JSON] = render_json_spec(spec)
        app[APP_KEY_SWAGGER_HTML] = render_swagger_html(app, layout)

    app.on_startup.append(build_docs)

    app.router.add_static(
        prefix=static_url_path,
        path=SWAGGER_UI_DIR_PATH,
        name=ROUTE_NAME_SWAGGER_STATIC,
    )
    app.router.add_get(
        path=spec_url_path,
        handler=json_spec_view,
        name=ROUTE_NAME_SPEC_VIEW,
        allow_head=False,
    )
    app.router.add_get(
        path=swagger_url_path,
        handler=swagger_view,
        name=ROUTE_NAME_SWAGGER_VIEW,
        allow_head=False,
    )
