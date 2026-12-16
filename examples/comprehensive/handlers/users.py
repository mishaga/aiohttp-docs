"""Handlers of users."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Response, docs
from examples.comprehensive.constants import USER_LINK
from examples.comprehensive.helpers import json_response
from examples.comprehensive.models.common import ErrorResponse, Page, PathUser
from examples.comprehensive.models.users import CreateUserRequest, CreateUserResponse, User


@docs(
    tags=["Users"],
    summary="List users",
    security=[{}, {"BearerAuth": []}],  # authorization is optional
    response_models={
        HTTPStatus.OK: Page[User],
    },
)
async def list_users(_: web.Request) -> web.Response:
    """Return a page of users."""
    user = User(id=1, first_name="John", last_name="Smith", is_active=True, orders=[])
    return json_response(Page[User](items=[user], total=1))


@docs(
    tags=["Users"],
    summary="Get user by ID",
    operation_id="getUser",
    path_model=PathUser,
    response_models={
        HTTPStatus.OK: User,
        HTTPStatus.BAD_REQUEST: ErrorResponse,
    },
)
async def user_info(request: web.Request) -> web.Response:
    """Return user details including their orders."""
    path = PathUser.model_validate(dict(request.match_info))
    return json_response(User(id=path.id, first_name="John", last_name="Smith", is_active=True, orders=[]))


@docs(
    tags=["Users"],
    summary="Create a new user",
    security=[{"BearerAuth": []}],  # only bearer token, no cookies
    body_model=CreateUserRequest,
    response_models={
        HTTPStatus.CREATED: Response(
            model=CreateUserResponse,
            description="User successfully created",
            links={"User": USER_LINK},
        ),
        HTTPStatus.BAD_REQUEST: Response(model=ErrorResponse, description="Validation failed"),
        HTTPStatus.CONFLICT: Response(model=ErrorResponse, description="User with this email already exists"),
        499: Response(description="Client closed the connection"),  # non-standard status code
    },
)
async def create_user(request: web.Request) -> web.Response:
    """Create a new user account."""
    body = CreateUserRequest.model_validate_json(await request.read())
    user = CreateUserResponse(id=1, first_name=body.first_name, last_name=body.last_name)
    return json_response(user, status=HTTPStatus.CREATED)
