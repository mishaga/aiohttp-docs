"""Request handlers."""

from http import HTTPStatus

from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import docs

from .models import CreateUserRequest, ErrorResponse, User


@docs(
    tags=["Users"],
    summary="Create a user",
    body_model=CreateUserRequest,
    response_models={
        HTTPStatus.CREATED: User,
        HTTPStatus.BAD_REQUEST: ErrorResponse,
    },
)
async def create_user(request: web.Request) -> web.Response:
    """Create a user.

    The library only describes the body, so validate it in the handler.
    """
    try:
        body = CreateUserRequest.model_validate_json(await request.read())
    except ValidationError as e:
        error = ErrorResponse(error_message=str(e))
        return web.json_response(text=error.model_dump_json(), status=HTTPStatus.BAD_REQUEST)

    user = User(id=1, name=body.name)
    return web.json_response(text=user.model_dump_json(), status=HTTPStatus.CREATED)
