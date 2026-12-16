"""Pydantic models."""

from pydantic import BaseModel, RootModel


class BookPath(BaseModel):
    """Path parameters."""

    book_id: int


class BookBody(BaseModel):
    """Data of a book."""

    title: str


class Book(BaseModel):
    """Book."""

    id: int
    title: str


class Books(RootModel[list[Book]]):
    """List of books."""


class ErrorResponse(BaseModel):
    """Error."""

    error_message: str
