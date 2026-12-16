"""Enums."""

from enum import StrEnum


class OrderStatus(StrEnum):
    """Order status."""

    CREATED = "created"
    PAID = "paid"
    DELIVERED = "delivered"
