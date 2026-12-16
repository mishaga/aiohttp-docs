"""Models of items."""

from decimal import Decimal

from pydantic import BaseModel, Field, PositiveInt


class PathItem(BaseModel):
    """Path parameters for item endpoints."""

    item_id: PositiveInt


class ItemResponse(BaseModel):
    """Item response model."""

    id: PositiveInt
    title: str
    price: Decimal
    in_stock: bool


class UpdateItemRequest(BaseModel):
    """Update item request body."""

    title: str | None = None
    price: Decimal | None = Field(default=None, gt=0)
    in_stock: bool | None = None


class Category(BaseModel):
    """Recursive model."""

    title: str
    children: list["Category"] = []
