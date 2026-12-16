"""Pydantic models."""

from pydantic import BaseModel


class Page[T](BaseModel):
    """Page of objects."""

    items: list[T]
    total: int


class User(BaseModel):
    """User."""

    id: int
    name: str


class Book(BaseModel):
    """Book."""

    isbn: str
    title: str
