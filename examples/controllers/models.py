"""Pydantic models."""

from pydantic import BaseModel


class Note(BaseModel):
    """Note."""

    text: str


class NotesResponse(BaseModel):
    """All notes."""

    notes: list[str]
