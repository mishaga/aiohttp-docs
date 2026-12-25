# aiohttp-docs

Auto-generate [OpenAPI 3.2](https://spec.openapis.org/oas/v3.2.1) specification and
[Swagger UI](https://swagger.io/open-source/swagger-ui/) documentation for
[aiohttp](https://docs.aiohttp.org/) web servers.  
Swagger version: <!-- SWAGGER_UI_VERSION_START -->[v5.36.0](https://github.com/swagger-api/swagger-ui/releases/tag/v5.36.0)<!-- SWAGGER_UI_VERSION_END -->

Annotate your route handlers with the `@docs()` decorator and call `setup_docs()` once at startup — the library
builds the full spec and serves both the JSON endpoint and the interactive Swagger UI.

**Python >= 3.13** is required.


## Installation

### With uv

```bash
uv add aiohttp-docs      # docs & typed views
uv add aiohttp-docs[di]  # additional: dependency injection
```

### With pip

```bash
pip install aiohttp-docs      # docs & typed views
pip install aiohttp-docs[di]  # additional: dependency injection
```


## Quick start

### Manual documentation creation

```python
from http import HTTPStatus

from aiohttp import web
from aiohttp_docs import Info, Response, docs, setup_docs
from pydantic import BaseModel, ValidationError


class UserResponse(BaseModel):
    id: int
    name: str


class CreateUserRequest(BaseModel):
    name: str
    age: int
    is_active: bool = True


class ErrorResponse(BaseModel):
    error_message: str


@docs(
    tags=["Users"],
    summary="Get current user",
    response_models={HTTPStatus.OK: UserResponse},
)
async def users_me(_: web.Request) -> web.Response:
    """Return the current user."""
    return web.json_response({"id": 1, "name": "John"})


@docs(
    tags=["Users"],
    summary="Create a new user",
    body_model=CreateUserRequest,
    response_models={
        HTTPStatus.CREATED: Response(model=UserResponse, description="User created"),
        HTTPStatus.BAD_REQUEST: ErrorResponse,
    },
)
async def users_create(request: web.Request) -> web.Response:
    try:
        body = CreateUserRequest.model_validate_json(await request.content.read())
    except ValidationError as e:
        return web.json_response({"error_message": str(e)}, status=HTTPStatus.BAD_REQUEST)

    return web.json_response({"id": 2, "name": body.name}, status=201)


def main() -> None:
    app = web.Application()

    app.router.add_post("/users", users_create)
    app.router.add_get("/users/me", users_me, allow_head=False)

    setup_docs(
        app,
        info=Info(
            title="My API",
            version="0.1.0",
        ),
        spec_url_path="/api/openapi.json",  # URL for OpenAPI Specification
        swagger_url_path="/api/docs",  # URL for Swagger
    )

    web.run_app(
        app,
        host="127.0.0.1",
        port=8080,
    )


if __name__ == "__main__":
    main()
```

After starting the server, open `http://127.0.0.1:8080/api/docs` to see the Swagger UI.

The page refers to the specification and to its static files by relative addresses, so it also works behind
a reverse proxy which adds a prefix to paths of the app (e.g. `/my-service/api/docs`).
For requests sent from the page to get the prefix too, describe it in `servers`:

```python
setup_docs(app, info=Info(title="My API", version="0.1.0"), servers=[Server(url="/my-service")])
```

Handlers wrapped in `functools.partial` are documented too, e.g. `partial(users_me, db=db)`.

### Documentation (and validation) based on types

Methods of `TypedView` declare what they need from a request, and return a Pydantic model (BaseModel or RootModel),
which is serialized to JSON (by alias).

1. Use `TypedView` as your base class for view
2. Return from `get`/`post`/`put`/`patch`/`delete` methods Pydantic models (or a tuple with model and status code)
3. Documentation will be created automatically, and you still can use `@docs` decorator to enrich it

```python
from datetime import UTC, datetime
from http import HTTPStatus
from typing import Literal

from aiohttp import web
from aiohttp_docs import Info, TypedView, setup_docs
from pydantic import BaseModel, RootModel


class UserFilters(BaseModel):
    ids: list[int] = []  # ?ids=1&ids=2
    name: str | None = None


class UserCreate(BaseModel):
    name: str


class User(BaseModel):
    id: int
    name: str
    created_at: datetime


class Users(RootModel[list[User]]):
    pass


class UsersView(TypedView):
    async def get(self, query: UserFilters) -> Users:
        # this function accepts and validates query-parameters;
        # it returns a Pydantic model (a root model in this case), the result will be serialised automatically
        users = [User(id=user_id, name="John", created_at=datetime.now(tz=UTC)) for user_id in query.ids]
        return Users(users)

    async def post(self, body: UserCreate) -> tuple[User, Literal[HTTPStatus.CREATED]]:
        # this function accepts and validates body as a JSON object;
        # it returns a tuple with Pydantic model and a status code
        user = User(id=1, name=body.name, created_at=datetime.now(tz=UTC))
        return user, HTTPStatus.CREATED

    async def delete(self) -> web.Response:
        # you still can return aiohttp.web.Response object (or any other StreamResponse inheritor) when needed
        return web.Response(status=HTTPStatus.NO_CONTENT)


def main() -> None:
    app = web.Application()
    app.router.add_view("/users", UsersView)
    setup_docs(app, info=Info(title="My API", version="0.1.0"))
    web.run_app(app)


if __name__ == "__main__":
    main()
```

| Argument | Source |
|---|---|
| `path` | Path parameters |
| `query` | Query string |
| `header` | Headers described in the model, names are case-insensitive: `Field(alias="X-Request-Id")` |
| `cookie` | Cookies |
| `body` | JSON body, `Content-Type` of the request must be `application/json` |

All arguments are optional: if a method doesn't declare an argument, it is not read from the request.
The request itself is available as `self.request`. Unknown arguments raise `TypeError` when the class is created.

| Returned value | Response |
|---|---|
| `model` | JSON with the status `200 OK` |
| `model, status` | JSON with the given status |
| `web.Response` | Returned as is, use it to set headers or to return an empty response |

If a method has several responses, list them in the annotation: `-> User | tuple[Error, Literal[HTTPStatus.NOT_FOUND]]`.

If the data is invalid, the method is not called, and the response is `400 Bad Request`:

```json
{"errors": [{"type": "missing", "loc": ["body", "name"], "msg": "Field required"}]}
```

If a method declares `body`, and a request has a body of another type (`text/plain`, a form, or no `Content-Type`
at all), the response is `415 Unsupported Media Type`. Types with the `+json` suffix are accepted too.
It protects an API with cookies from CSRF: a browser sends such bodies from a page of another site,
and `application/json` requires a CORS permission.

To change the format, catch `InvalidRequestError` in a middleware. It is a subclass of `web.HTTPBadRequest`:
`argument` is the invalid part of the request (`path`, `query`, `header`, `cookie` or `body`),
and `validation_error` is the original `ValidationError` of Pydantic.

```python
from http import HTTPStatus

from aiohttp import web
from aiohttp.typedefs import Handler

from aiohttp_docs import InvalidRequestError


@web.middleware
async def errors_middleware(request: web.Request, handler: Handler) -> web.StreamResponse:
    try:
        return await handler(request)
    except InvalidRequestError as e:
        message = f"Invalid {e.argument}: {e.validation_error.error_count()} error(s)"
        return web.json_response({"message": message}, status=HTTPStatus.UNPROCESSABLE_ENTITY)
```

#### Access to `TypedView`

Override `check_access()` to reject requests before their data is read and validated.

```python
from aiohttp import web
from aiohttp_docs import TypedView


class AuthorizedView(TypedView):
    async def check_access(self) -> None:
        if self.request.headers.get("Authorization") != "Bearer <secret>":
            raise web.HTTPUnauthorized
```

It doesn't affect the documentation, describe `security` in `@docs()` or `setup_docs()` to reflect this.

#### Documentation of `TypedView`

All methods of `TypedView` are documented by their annotations, even without `@docs()`: arguments become parameters and
a request body, returned models become responses, and a docstring becomes a description.

| Annotation | Documented response |
|---|---|
| `User` | `200` |
| `tuple[User, Literal[HTTPStatus.CREATED]]` | `201` |
| `User \| tuple[Error, Literal[404, 409]]` | `200`, `404` and `409` |
| `User \| Admin` | `200` with any of the models |
| `tuple[User, HTTPStatus]`, `web.Response` | None, as the status is unknown |

Type aliases work too, for example `type Created[T] = tuple[T, Literal[HTTPStatus.CREATED]]` and `-> Created[User]`.

Use `@docs()` to add what the annotations don't describe. It takes precedence over them, and its `response_models`
are added to the annotated ones, so a response with a known status needs only a description:

```python
from http import HTTPStatus
from typing import Literal

from aiohttp import web
from aiohttp_docs import Response, TypedView, docs
from pydantic import BaseModel


class UserPath(BaseModel):
    user_id: int


class User(BaseModel):
    id: int


class UserView(TypedView):
    @docs(
        tags=["Users"],
        summary="Create a user",
        response_models={
            HTTPStatus.CREATED: Response(description="User created"),  # the model is taken from the annotation
            HTTPStatus.CONFLICT: Response(description="User already exists"),
        },
    )
    async def put(self, path: UserPath) -> tuple[User, Literal[HTTPStatus.CREATED]]:
        if path.user_id == 1:
            raise web.HTTPConflict
        return User(id=path.user_id), HTTPStatus.CREATED
```

The `400 Bad Request` response for invalid data is added to all methods which have arguments. If you change this response
in a middleware, override the class method `get_invalid_request_responses()`, for example in a common parent of your views.
It affects only the documentation. Return an empty dict to remove the response from it.

```python
from http import HTTPStatus

from aiohttp_docs import Response, Responses, TypedView
from pydantic import BaseModel


class ErrorResponse(BaseModel):
    message: str


class MyBaseView(TypedView):
    @classmethod
    def get_invalid_request_responses(cls) -> Responses:
        return {HTTPStatus.UNPROCESSABLE_ENTITY: Response(model=ErrorResponse, description="Invalid data")}
```

To change the response of one method, describe it in `response_models` of `@docs()`.

## Dependency injection in `TypedView`

`InjectableTypedView` is `TypedView` whose `__init__` receives services, repositories and clients from
[aiohttp-di](https://pypi.org/project/aiohttp-di/). It requires the `di` extra: `pip install aiohttp-docs[di]`.

```python
from aiohttp import web
from aiohttp_di import provide, validate_views
from aiohttp_docs import Info, setup_docs
from aiohttp_docs.di import InjectableTypedView
from pydantic import BaseModel


class UserPath(BaseModel):
    user_id: int


class User(BaseModel):
    id: int
    name: str


class UsersRepository:
    async def get(self, user_id: int) -> User:
        return User(id=user_id, name="John")


class UserView(InjectableTypedView):
    def __init__(self, request: web.Request, users_repository: UsersRepository) -> None:
        super().__init__(request)
        self.__users_repository = users_repository

    async def get(self, path: UserPath) -> User:
        return await self.__users_repository.get(path.user_id)


def main() -> None:
    app = web.Application()
    app.router.add_view("/users/{user_id}", UserView)
    provide(app, UsersRepository, factory=UsersRepository)
    validate_views(app)
    setup_docs(app, info=Info(title="My API", version="0.1.0"))
    web.run_app(app)


if __name__ == "__main__":
    main()
```

Dependencies are injected into `__init__`, and data of the request into methods, as in `TypedView`.
In tests the view can be created with explicit dependencies: `UserView(request, users_repository=fake)`.


## Examples

More runnable examples are in [examples](examples/README.md).
