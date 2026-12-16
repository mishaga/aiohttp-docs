"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import docs

from .models import User


@docs(tags=["Users"], summary="Get a user", response_models={HTTPStatus.OK: User})
async def get_user(_: web.Request) -> web.Response:
    """Require the scope from the global security."""
    return web.json_response(text=User(name="John").model_dump_json())


@docs(
    tags=["Users"],
    summary="Create a user",
    security=[{"OAuth2": ["users:read", "users:write"]}],
    body_model=User,
    response_models={HTTPStatus.CREATED: User},
)
async def create_user(request: web.Request) -> web.Response:
    """Require both scopes."""
    user = User.model_validate_json(await request.read())
    return web.json_response(text=user.model_dump_json(), status=HTTPStatus.CREATED)
