"""Pydantic models."""

from pydantic import BaseModel


class Status(BaseModel):
    """Status."""

    status: str
