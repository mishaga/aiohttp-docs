"""Pydantic models."""

from pydantic import BaseModel, RootModel


class UserPath(BaseModel):
    """Path parameters."""

    user_id: int


class UserBody(BaseModel):
    """Data of a user."""

    name: str


class User(BaseModel):
    """User."""

    id: int
    name: str


class Order(BaseModel):
    """Order."""

    id: int


class Orders(RootModel[list[Order]]):
    """List of orders."""
