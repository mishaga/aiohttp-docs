"""Models of deprecated endpoints."""

from pydantic import BaseModel


class LegacyUsersResponse(BaseModel):
    """Legacy response with flat user list."""

    users: list[str]
