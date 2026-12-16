"""Pydantic models."""

from pydantic import BaseModel


class Pong(BaseModel):
    """Pong."""

    message: str
