"""Pydantic models."""

from pydantic import BaseModel


class ItemPath(BaseModel):
    """Path parameters."""

    item_id: int


class ItemBody(BaseModel):
    """Request body."""

    title: str


class Item(BaseModel):
    """Item."""

    id: int
    title: str
