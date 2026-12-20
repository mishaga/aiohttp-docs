"""Constants."""

from datetime import UTC, datetime
from typing import Final

from .models import User

USERS: Final[tuple[User, ...]] = (
    User(id=1, name="John", created_at=datetime(2025, 1, 1, tzinfo=UTC)),
    User(id=2, name="Kate", created_at=datetime(2025, 6, 1, tzinfo=UTC)),
)
