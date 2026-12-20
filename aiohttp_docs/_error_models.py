"""Models of error responses."""

from pydantic import BaseModel, Field


class ValidationErrorItem(BaseModel):
    """Description of one mistake in a request."""

    type: str = Field(examples=["missing"])
    loc: list[str | int] = Field(
        description="Part of the request (path, query, header, cookie, body) and a path to the value in it",
        examples=[["body", "name"]],
    )
    msg: str = Field(examples=["Field required"])


class ValidationErrorResponse(BaseModel):
    """Response of `TypedView` to an invalid request."""

    errors: list[ValidationErrorItem]
