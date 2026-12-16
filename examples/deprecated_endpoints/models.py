"""Pydantic models."""

from pydantic import BaseModel, Field


class Status(BaseModel):
    """Status."""

    status: str
    code: int | None = Field(default=None, deprecated=True, description="Use `status` instead")
