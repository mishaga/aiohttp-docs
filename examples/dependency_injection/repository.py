"""Repository of users, it is created once and shared between all views."""

from .models import User


class UsersRepository:
    """Keeps users in memory."""

    def __init__(self) -> None:
        """Create a repository with one user."""
        self.__users = {1: User(id=1, name="John")}

    async def get_all(self) -> list[User]:
        """Return all users."""
        return list(self.__users.values())

    async def get(self, user_id: int) -> User | None:
        """Return a user, or None if there is no such user."""
        return self.__users.get(user_id)

    async def create(self, name: str) -> User:
        """Save a new user."""
        user = User(id=max(self.__users, default=0) + 1, name=name)
        self.__users[user.id] = user
        return user
