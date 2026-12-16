"""Pydantic models."""

from pydantic import BaseModel, Field, computed_field


class Color(BaseModel):
    """Color."""

    name: str


class Rectangle(BaseModel):
    """Rectangle."""

    width: int
    height: int
    color: Color = Field(serialization_alias="fillColor")  # `color` in a request, `fillColor` in a response

    @computed_field  # type: ignore[prop-decorator]
    @property
    def area(self) -> int:
        """Area, it is only in a response."""
        return self.width * self.height
