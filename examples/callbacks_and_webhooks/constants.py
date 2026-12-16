"""Constants."""

from http import HTTPStatus
from typing import Final

from aiohttp_docs import (
    ApiEndpoint,
    Callback,
    Response,
    SecurityRequirement,
    SecurityScheme,
    SecuritySchemeIn,
    SecuritySchemeType,
    Webhook,
)

from .models import Maintenance, Report

SECURITY_SCHEMES: Final[dict[str, SecurityScheme]] = {
    "Bearer": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer"),
    "Signature": SecurityScheme(
        type=SecuritySchemeType.API_KEY,
        location=SecuritySchemeIn.HEADER,
        name="X-Signature",
        description="Signature of the request body, the server adds it to webhooks",
    ),
}

# It is applied to callbacks and webhooks too, so they override it
SECURITY: Final[list[SecurityRequirement]] = [{"Bearer": []}]

REPORT_READY: Final[Callback] = Callback(
    url="{$request.body#/callback_url}",  # it is taken from the field `callback_url` of the request body
    endpoint=ApiEndpoint(
        summary="Report is ready",
        description="The request is repeated until the response is 204",
        security=[],  # the server doesn't send any credentials
        body_model=Report,
        response_models={HTTPStatus.NO_CONTENT: Response(description="Report received")},
    ),
)

WEBHOOKS: Final[list[Webhook]] = [
    Webhook(
        name="maintenancePlanned",
        endpoint=ApiEndpoint(
            tags=["Maintenance"],
            summary="Maintenance is planned",
            security=[{"Signature": []}],  # the server signs the request
            body_model=Maintenance,
            response_models={HTTPStatus.NO_CONTENT: Response(description="Notification received")},
        ),
    ),
]
