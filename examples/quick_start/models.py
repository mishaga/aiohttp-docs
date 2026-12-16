"""Pydantic models."""

from pydantic import BaseModel


class User(BaseModel):
    """User."""

    id: int
    name: str
