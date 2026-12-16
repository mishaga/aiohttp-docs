"""Pydantic models."""

from pydantic import BaseModel


class CacheSettings(BaseModel):
    """Cache settings."""

    ttl_seconds: int


class SearchRequest(BaseModel):
    """Search request."""

    words: list[str]


class SearchResponse(BaseModel):
    """Search response."""

    found: list[str]


class EchoResponse(BaseModel):
    """Echo response."""

    method: str
