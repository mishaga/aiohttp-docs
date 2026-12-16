"""Enums."""

from enum import StrEnum


class OrderStatus(StrEnum):
    """Order status enum."""

    CREATED = "created"
    PAID = "paid"
    SENT = "sent"
    DELIVERED = "delivered"
