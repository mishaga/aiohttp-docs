"""Pydantic models."""

from pydantic import BaseModel, Field, RootModel


class UserPath(BaseModel):
    """Path parameters."""

    user_id: int


class UserCreate(BaseModel):
    """Request body."""

    name: str = Field(min_length=1)


class User(BaseModel):
    """User."""

    id: int
    name: str


class Users(RootModel[list[User]]):
    """List of users."""
