"""Models of users."""

from pydantic import BaseModel, Field, PositiveInt

from .orders import Order


class User(BaseModel):
    """User model."""

    id: PositiveInt
    first_name: str
    last_name: str
    is_active: bool
    orders: list[Order]


class CreateUserRequest(BaseModel):
    """Create user request body."""

    first_name: str
    last_name: str
    email: str = Field(examples=["john@example.com"])
    age: int = Field(ge=18)


class CreateUserResponse(BaseModel):
    """Created user response."""

    id: PositiveInt
    first_name: str
    last_name: str
