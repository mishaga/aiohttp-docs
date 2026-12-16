"""Models of system endpoints."""

from pydantic import BaseModel


class EchoResponse(BaseModel):
    """Echo response."""

    method: str


class Stats(BaseModel):
    """Statistics."""

    users_count: int
    orders_count: int
