"""Pydantic models."""

from decimal import Decimal

from pydantic import BaseModel, RootModel

from .enums import Currency


class Money(BaseModel):
    """Money."""

    amount: Decimal
    currency: Currency


class OrderItem(BaseModel):
    """Item of an order."""

    title: str
    price: Money


class Order(BaseModel):
    """Order with nested models."""

    id: int
    items: list[OrderItem]
    discounts: dict[str, Money]


class Category(BaseModel):
    """Recursive model."""

    title: str
    children: list["Category"] = []


class Tags(RootModel[list[str]]):
    """JSON array."""
