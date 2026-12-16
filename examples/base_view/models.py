"""Pydantic models."""

from datetime import datetime

from pydantic import BaseModel, Field, RootModel


class UserPath(BaseModel):
    """Path parameters."""

    user_id: int


class UserFilters(BaseModel):
    """Query parameters."""

    ids: list[int] = Field(default=[], alias="id", description="Can be repeated: `?id=1&id=2`")
    name: str | None = None
    created_after: datetime | None = None


class UserCreate(BaseModel):
    """Request body."""

    name: str = Field(min_length=1)


class User(BaseModel):
    """User."""

    id: int
    name: str
    created_at: datetime


class Users(RootModel[list[User]]):
    """List of users."""
