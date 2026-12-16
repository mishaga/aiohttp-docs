"""Handlers of payments."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs
from examples.comprehensive.helpers import json_response
from examples.comprehensive.models.common import ErrorResponse
from examples.comprehensive.models.payments import Payment


@docs(
    tags=["Payments"],
    summary="Create a payment",
    security=[{"BearerAuth": [], "MutualTLS": []}],  # both schemes are required
    body_model=Payment,
    response_models={
        HTTPStatus.CREATED: Payment,
        HTTPStatus.BAD_REQUEST: ErrorResponse,
    },
)
async def create_payment(request: web.Request) -> web.Response:
    """Pay with a card or with a bank transfer."""
    payment = Payment.model_validate_json(await request.read())
    return json_response(payment, status=HTTPStatus.CREATED)
