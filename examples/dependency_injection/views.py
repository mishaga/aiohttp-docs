"""Views, the repository is injected into `__init__`, and data of a request into methods."""

from http import HTTPStatus
from typing import Literal

from aiohttp import web

from aiohttp_docs import Response, docs
from aiohttp_docs.di import InjectableTypedView

from .models import User, UserCreate, UserPath, Users
from .repository import UsersRepository


class UsersView(InjectableTypedView):
    """View for a list of users."""

    def __init__(self, request: web.Request, users_repository: UsersRepository) -> None:
        """Receive the repository from aiohttp-di."""
        super().__init__(request)
        self.__users_repository = users_repository

    async def get(self) -> Users:
        """List users."""
        return Users(await self.__users_repository.get_all())

    async def post(self, body: UserCreate) -> tuple[User, Literal[HTTPStatus.CREATED]]:
        """Create a user."""
        return await self.__users_repository.create(body.name), HTTPStatus.CREATED


class UserView(InjectableTypedView):
    """View for one user."""

    def __init__(self, request: web.Request, users_repository: UsersRepository) -> None:
        """Receive the repository from aiohttp-di."""
        super().__init__(request)
        self.__users_repository = users_repository

    @docs(response_models={HTTPStatus.NOT_FOUND: Response(description="User not found")})
    async def get(self, path: UserPath) -> User:
        """Get a user."""
        user = await self.__users_repository.get(path.user_id)
        if user is None:
            raise web.HTTPNotFound
        return user
