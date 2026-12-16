"""Pydantic models."""

from pydantic import BaseModel


class Credentials(BaseModel):
    """Received credentials."""

    authorization: str | None
    api_key_header: str | None
    api_key_query: str | None
    api_key_cookie: str | None
