"""Request handlers."""

from http import HTTPStatus

from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import Response, docs

from .models import Settings, SettingsCookies, SettingsHeaders


@docs(
    tags=["Settings"],
    summary="Get settings",
    header_model=SettingsHeaders,
    cookie_model=SettingsCookies,
    response_models={
        HTTPStatus.OK: Settings,
        HTTPStatus.BAD_REQUEST: Response(description="Invalid headers or cookies"),
    },
)
async def get_settings(request: web.Request) -> web.Response:
    """Return the settings passed in headers and cookies.

    Browsers don't let Swagger UI send cookies with "Try it out", so check them with curl:
    `curl -H "X-Request-Id: 1" -b "theme=dark" http://localhost:8080/settings`
    """
    try:
        # names of headers are case-insensitive, and names of fields are not
        headers = SettingsHeaders.model_validate({name.lower(): value for name, value in request.headers.items()})
        cookies = SettingsCookies.model_validate(dict(request.cookies))
    except ValidationError as e:
        raise web.HTTPBadRequest(text=str(e)) from e

    settings = Settings(request_id=headers.request_id, client_version=headers.client_version, theme=cookies.theme)
    return web.json_response(text=settings.model_dump_json())
