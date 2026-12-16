"""Request handlers."""

from http import HTTPStatus

from aiohttp import web

from aiohttp_docs import Link, Response, docs

from .models import Order, Orders, User, UserBody, UserPath


@docs(
    tags=["Users"],
    summary="Create a user",
    body_model=UserBody,
    response_models={
        HTTPStatus.CREATED: Response(
            model=User,
            links={
                # `id` from the response is `user_id` in the path of another operation
                "GetUser": Link(
                    operation_id="getUser",
                    parameters={"user_id": "$response.body#/id"},
                    description="Get the created user",
                ),
                # an operation without an ID, `/` in its path is replaced with `~1`
                "ListOrders": Link(
                    operation_ref="#/paths/~1users~1{user_id}~1orders/get",
                    parameters={"user_id": "$response.body#/id"},
                    description="List orders of the created user",
                ),
            },
        ),
    },
)
async def create_user(request: web.Request) -> web.Response:
    """Create a user."""
    body = UserBody.model_validate_json(await request.read())
    return web.json_response(text=User(id=1, name=body.name).model_dump_json(), status=HTTPStatus.CREATED)


@docs(
    tags=["Users"],
    summary="Get a user",
    operation_id="getUser",
    path_model=UserPath,
    response_models={HTTPStatus.OK: User},
)
async def get_user(request: web.Request) -> web.Response:
    """Return a user."""
    path = UserPath.model_validate(dict(request.match_info))
    return web.json_response(text=User(id=path.user_id, name="John").model_dump_json())


@docs(
    tags=["Orders"],
    summary="List orders of a user",
    path_model=UserPath,
    response_models={HTTPStatus.OK: Orders},
)
async def list_user_orders(_: web.Request) -> web.Response:
    """Return orders of a user."""
    return web.json_response(text=Orders([Order(id=1)]).model_dump_json())
