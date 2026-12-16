"""Models of orders."""

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, PositiveFloat, PositiveInt
from pydantic.json_schema import SkipJsonSchema

from aiohttp_docs import Example
from examples.comprehensive.enums import OrderStatus
from examples.comprehensive.helpers import utc_today


class Order(BaseModel):
    """Order model."""

    id: PositiveInt
    created_at: datetime
    amount: PositiveFloat
    status: OrderStatus
    items_count: PositiveInt


class OrdersQuery(BaseModel):
    """Query parameters for listing orders."""

    date_from: date = Field(
        alias="from",
        default_factory=utc_today,
        description="Start date (inclusive)",
        examples=[
            Example(value="2024-01-01", summary="Start of 2024"),
            Example(value="2025-06-15"),
        ],
    )
    date_to: date = Field(
        alias="to",
        default_factory=utc_today,
        description="End date (inclusive)",
    )
    status: OrderStatus | None = Field(default=None, description="Filter by order status")
    min_amount: Decimal | None = Field(default=None, description="Minimum order amount", ge=0)
    page_size: int | None = Field(default=None, description="Is not used anymore", deprecated=True)
    debug: SkipJsonSchema[bool] = False  # is not shown in the documentation


class AuthHeader(BaseModel):
    """Header parameters for authenticated endpoints."""

    x_api_key: str = Field(alias="X-Api-Key", description="API key for authentication")
    x_request_id: str | None = Field(default=None, alias="X-Request-Id", description="Optional request tracing ID")


class LocaleCookie(BaseModel):
    """Cookie parameters."""

    locale: str = Field(default="en", description="Language of the response", examples=["en", "es"])


class OrdersSearchRequest(BaseModel):
    """Search request, which doesn't fit into a query string."""

    ids: list[PositiveInt] = []
    statuses: list[OrderStatus] = []


class OrderListResponse(BaseModel):
    """Paginated order list response."""

    items: list[Order]
    total: int
