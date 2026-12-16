"""Pydantic models."""

from datetime import date

from pydantic import BaseModel, Field
from pydantic.json_schema import SkipJsonSchema

from aiohttp_docs import Example

from .enums import OrderStatus


class OrdersPath(BaseModel):
    """Path parameters, they are always required."""

    user_id: int = Field(description="User ID", examples=[1, 42])


class OrdersQuery(BaseModel):
    """Query parameters."""

    date_from: date = Field(
        alias="from",  # name of the parameter in a request
        description="Start date (inclusive)",
        examples=[
            Example(value="2025-01-01", summary="Start of 2025"),
            Example(value="2025-06-15"),
        ],
    )
    status: OrderStatus | None = Field(default=None, description="Filter by status")
    limit: int = Field(default=20, ge=1, le=100)
    page_size: int | None = Field(default=None, deprecated="Use `limit` instead")
    debug: SkipJsonSchema[bool] = False  # works, but is not shown in the documentation


class OrdersFilter(BaseModel):
    """Parsed parameters."""

    user_id: int
    date_from: date
    status: OrderStatus | None
    limit: int
