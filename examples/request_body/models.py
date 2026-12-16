"""Pydantic models."""

from pydantic import BaseModel, Field


class CreateUserRequest(BaseModel):
    """Request body: constraints, defaults, descriptions and examples are shown in the documentation."""

    name: str = Field(min_length=1, max_length=50, description="Full name", examples=["John Smith"])
    age: int = Field(ge=18, examples=[42])
    email: str | None = None
    is_active: bool = True


class User(BaseModel):
    """Created user."""

    id: int
    name: str


class ErrorResponse(BaseModel):
    """Error."""

    error_message: str
