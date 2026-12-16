"""Request handlers."""

from decimal import Decimal
from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .enums import Currency
from .models import Category, Money, Order, OrderItem, Tags


@docs(tags=["Nested"], summary="Get an order", response_models={HTTPStatus.OK: Order})
async def get_order(_: web.Request) -> web.Response:
    """Return a model with nested models and an enum."""
    price = Money(amount=Decimal("9.99"), currency=Currency.EUR)
    order = Order(id=1, items=[OrderItem(title="Book", price=price)], discounts={"SALE": price})
    return web.json_response(text=order.model_dump_json())


@docs(tags=["Recursive"], summary="Get a category tree", response_models={HTTPStatus.OK: Category})
async def get_category_tree(_: web.Request) -> web.Response:
    """Return a model which refers to itself."""
    category = Category(title="Books", children=[Category(title="Fiction"), Category(title="Science")])
    return web.json_response(text=category.model_dump_json())


@docs(tags=["Root"], summary="Replace tags", body_model=Tags, response_models={HTTPStatus.OK: Tags})
async def update_tags(request: web.Request) -> web.Response:
    """Receive and return a JSON array, and not an object."""
    tags = Tags.model_validate_json(await request.read())
    return web.json_response(text=tags.model_dump_json())
