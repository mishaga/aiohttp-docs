"""Pydantic models."""

from pydantic import BaseModel


class Report(BaseModel):
    """Report."""

    title: str
    rows_count: int


class ErrorResponse(BaseModel):
    """Error."""

    error_message: str
