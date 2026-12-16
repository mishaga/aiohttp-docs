"""Shared models."""

from pydantic import BaseModel, PositiveInt


class PathUser(BaseModel):
    """Path User model."""

    id: PositiveInt


class ErrorResponse(BaseModel):
    """Error response model."""

    error_message: str


class Page[T](BaseModel):
    """Generic page of objects."""

    items: list[T]
    total: int
