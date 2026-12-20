"""Views, they are documented by annotations, and `@docs()` adds the rest."""

import logging
from datetime import UTC, datetime
from http import HTTPStatus
from typing import Literal

from aiohttp import web

from aiohttp_docs import Response, TypedView, docs

from .constants import USERS
from .models import User, UserCreate, UserFilters, UserPath, Users

logger = logging.getLogger()


class UsersView(TypedView):
    """View for a list of users."""

    @docs(summary="List users")
    async def get(self, query: UserFilters) -> Users:
        """Return users which match the filters."""
        return Users(
            [
                user
                for user in USERS
                if (not query.ids or user.id in query.ids)
                and (query.name is None or user.name == query.name)
                and (query.created_after is None or user.created_at > query.created_after)
            ],
        )

    @docs(
        summary="Create a user",
        response_models={
            HTTPStatus.CREATED: Response(description="User created"),
        },
    )
    async def post(self, body: UserCreate) -> tuple[User, Literal[HTTPStatus.CREATED]]:
        """Return the created user and a status, the user is not saved."""
        user = User(
            id=len(USERS) + 1,
            name=body.name,
            created_at=datetime.now(tz=UTC),
        )
        return user, HTTPStatus.CREATED


class UserView(TypedView):
    """View for one user."""

    @docs(
        summary="Get a user",
        response_models={
            HTTPStatus.NOT_FOUND: Response(description="User not found"),
        },
    )
    async def get(self, path: UserPath) -> User:
        """Return a user."""
        for user in USERS:
            if user.id == path.user_id:
                return user
        raise web.HTTPNotFound

    @docs(
        summary="Delete a user",
        response_models={
            HTTPStatus.NO_CONTENT: Response(description="User deleted"),
        },
    )
    async def delete(self, path: UserPath) -> web.Response:
        """Return `web.Response`, as there is no model for an empty response."""
        logger.info("Deleting user %d", path.user_id)
        return web.Response(status=HTTPStatus.NO_CONTENT)
