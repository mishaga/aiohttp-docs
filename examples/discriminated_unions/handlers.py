"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .models import Payment


@docs(
    tags=["Payments"],
    summary="Create a payment",
    body_model=Payment,
    response_models={HTTPStatus.CREATED: Payment},
)
async def create_payment(request: web.Request) -> web.Response:
    """Pay with a card or with a bank transfer."""
    payment = Payment.model_validate_json(await request.read())
    return web.json_response(text=payment.model_dump_json(), status=HTTPStatus.CREATED)
