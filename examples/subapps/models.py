"""Pydantic models."""

from pydantic import BaseModel


class ShopInfo(BaseModel):
    """Information about the shop."""

    title: str


class Stats(BaseModel):
    """Statistics."""

    users_count: int
