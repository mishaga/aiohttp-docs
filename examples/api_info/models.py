"""Pydantic models."""

from pydantic import BaseModel


class Version(BaseModel):
    """API version."""

    version: str
