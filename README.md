# aiohttp-docs

Auto-generate [OpenAPI 3.2](https://spec.openapis.org/oas/v3.2.1) specification and
[Swagger UI](https://swagger.io/open-source/swagger-ui/) documentation for
[aiohttp](https://docs.aiohttp.org/) web servers.  
Swagger version: <!-- SWAGGER_UI_VERSION_START -->[v5.36.0](https://github.com/swagger-api/swagger-ui/releases/tag/v5.36.0)<!-- SWAGGER_UI_VERSION_END -->

Annotate your route handlers with the `@docs()` decorator and call `setup_docs()` once at startup — the library
builds the full spec and serves both the JSON endpoint and the interactive Swagger UI.

**Python >= 3.13** is required.


## Installation

```bash
pip install aiohttp-docs
```

With [dependency injection](#dependency-injection-in-typedview) for `TypedView`:

```bash
pip install aiohttp-docs[di]
```


## Quick start

```python
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import Info, docs, setup_docs


class UserResponse(BaseModel):
    id: int
    name: str


@docs(
    tags=["Users"],
    summary="Get current user",
    response_models={HTTPStatus.OK: UserResponse},
)
async def users_me(_: web.Request) -> web.Response:
    """Return the current user."""
    return web.json_response({"id": 1, "name": "John"})


def main() -> None:
    app = web.Application()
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

    web.run_app(app)


if __name__ == "__main__":
    main()
```

After starting the server, open `http://localhost:8080/api/docs` to see the Swagger UI.

Handlers wrapped in `functools.partial` are documented too, e.g. `partial(users_me, db=db)`.


## Examples

More runnable examples are in [examples](examples/README.md).


### Request body and response models

Use `body_model` to describe the JSON request body.
Use `response_models` to document possible responses — keys are HTTP status codes (as `int` or `HTTPStatus`),
values are Pydantic models or `Response(model=..., description=...)` dicts.

Request models are described as Pydantic validates them, and response models as Pydantic serializes them (with computed
fields and serialization aliases). If these schemas differ for one model, it appears in the specification twice:
as `Model-Input` and `Model-Output`.

`"default": null` is omitted from the schemas: `None` usually means that there is no value, and some generators of clients
make fields with any default value required. Other default values are kept. To keep `null` for a field, set it explicitly:
`Field(default=None, json_schema_extra={"default": None})`. To make all fields with default values required in responses,
use `ConfigDict(json_schema_serialization_defaults_required=True)` in the model.

```python
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel, ValidationError

from aiohttp_docs import Info, Response, docs, setup_docs


class CreateUserRequest(BaseModel):
    name: str
    age: int
    is_active: bool = True


class CreateUserResponse(BaseModel):
    id: int
    name: str


class ErrorResponse(BaseModel):
    error_message: str


@docs(
    tags=["Users"],
    summary="Create a new user",
    body_model=CreateUserRequest,
    response_models={
        HTTPStatus.CREATED: Response(model=CreateUserResponse, description="User created"),
        HTTPStatus.BAD_REQUEST: ErrorResponse,
    },
)
async def users_create(request: web.Request) -> web.Response:
    try:
        body = CreateUserRequest.model_validate_json(await request.content.read())
    except ValidationError as e:
        return web.json_response({"error_message": str(e)}, status=HTTPStatus.BAD_REQUEST)

    return web.json_response({"id": 1, "name": body.name}, status=201)


def main() -> None:
    app = web.Application()
    app.router.add_post("/users", users_create)
    setup_docs(app, info=Info(title="My API", version="0.1.0"))
    web.run_app(app)


if __name__ == "__main__":
    main()
```


### Path, query, header, and cookie parameters (and examples for them)

Define Pydantic models for each parameter location and pass them to the decorator.

```python
from datetime import date, datetime, UTC
from decimal import Decimal
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel, Field
from aiohttp_docs import Example, Info, docs, setup_docs


def utc_today() -> date:
    return datetime.now(tz=UTC).date()


class UserOrdersInfo(BaseModel):
    user_id: int
    orders_count: int
    total_amount: Decimal
    date_from: date = Field(alias="from")
    date_to: date = Field(alias="to")


class PathParams(BaseModel):
    user_id: int


class QueryParams(BaseModel):
    date_from: date = Field(
        alias="from",
        default_factory=utc_today,
        description="Date from (including); Defaults to today",
        examples=[  # examples for "from" field
            Example(value="1970-01-01", summary="Start of UNIX Era"),
            Example(value="2020-10-10"),
            Example(value="2021-11-21"),
            Example(value=utc_today().isoformat(), summary="Today"),
        ],
    )
    date_to: date = Field(
        alias="to",
        default_factory=utc_today,
        description="Date to (including); Defaults to today",
    )


@docs(
    tags=["Admin", "Users", "Orders"],
    summary="List user orders",
    response_models={HTTPStatus.OK: UserOrdersInfo},
    path_model=PathParams,
    query_model=QueryParams,
)
async def admin_user_orders_info(request: web.Request) -> web.Response:
    user_id = int(request.match_info["user_id"])
    dates = QueryParams.model_validate(request.query)
    return web.json_response(
        {
            "user_id": user_id,
            "orders_count": 17,
            "total_amount": 139.95,
            "from": dates.date_from.isoformat(),
            "to": dates.date_to.isoformat(),
        }
    )


def main() -> None:
    app = web.Application()
    app.router.add_get("/admin/user/{user_id}/orders", admin_user_orders_info, allow_head=False)
    setup_docs(app, info=Info(title="My API", version="0.1.0"))
    web.run_app(app)


if __name__ == "__main__":
    main()
```


Path parameters which are not described in `path_model` or `parameters` are added to the documentation as strings,
because OpenAPI requires all of them. Use `path_model` to set their types and descriptions.

If a described path parameter is not in the path (e.g. `user_id` for `/users/{id}`), the app fails on startup. So a handler
which is used for both `/users` and `/users/{user_id}` can't have one `path_model` for them.


### Class-based views

The `@docs()` decorator works on individual methods of `aiohttp.web.View` subclasses.

```python
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import Info, Response, docs, setup_docs


class Item(BaseModel):
    id: int


class ItemResponse(BaseModel):
    id: int
    title: str


class ItemBody(BaseModel):
    title: str


class ItemView(web.View):
    @docs(
        tags=["Items"],
        summary="Get item by ID",
        path_model=Item,
        response_models={HTTPStatus.OK: ItemResponse},
    )
    async def get(self) -> web.Response:
        item_id = int(self.request.match_info["id"])
        return web.json_response({"id": item_id, "title": "Thing"})

    @docs(
        tags=["Items"],
        summary="Update item",
        path_model=Item,
        body_model=ItemBody,
        response_models={
            HTTPStatus.OK: Response(model=ItemResponse, description="Item updated"),
        },
    )
    async def put(self) -> web.Response:
        item_id = int(self.request.match_info["id"])
        body = ItemBody.model_validate_json(await self.request.content.read())
        return web.json_response({"id": item_id, "title": body.title})

    @docs(
        tags=["Items"],
        summary="Delete item",
        path_model=Item,
        response_models={
            HTTPStatus.NO_CONTENT: Response(description="Item deleted"),
        },
    )
    async def delete(self) -> web.Response:
        return web.Response(status=HTTPStatus.NO_CONTENT)


def main() -> None:
    app = web.Application()
    app.router.add_view("/items/{id}", ItemView)
    setup_docs(app, info=Info(title="My API", version="0.1.0"))
    web.run_app(app)


if __name__ == "__main__":
    main()
```


### TypedView: Pydantic models instead of requests and responses

Methods of `TypedView` declare what they need from a request, and return a Pydantic model, which is serialized to JSON
(by alias).

```python
from datetime import UTC, datetime
from http import HTTPStatus
from typing import Literal

from aiohttp import web
from pydantic import BaseModel, RootModel

from aiohttp_docs import Info, TypedView, setup_docs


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
        return Users([User(id=user_id, name="John", created_at=datetime.now(tz=UTC)) for user_id in query.ids])

    async def post(self, body: UserCreate) -> tuple[User, Literal[HTTPStatus.CREATED]]:
        return User(id=1, name=body.name, created_at=datetime.now(tz=UTC)), HTTPStatus.CREATED

    async def delete(self) -> web.Response:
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
| `body` | JSON body |

All arguments are optional: if a method doesn't declare an argument, it is not read from the request.
The request itself is available as `self.request`. Unknown arguments raise `TypeError` when the class is created.

| Returned value | Response |
|---|---|
| `model` | JSON with the status `200 OK` |
| `model, status` | JSON with the given status |
| `web.Response` | Returned as is, use it to set headers or to return an empty response |

If a method has several responses, list them in the annotation:
`-> User | tuple[Error, Literal[HTTPStatus.NOT_FOUND]]`.

If the data is invalid, the method is not called, and the response is `400 Bad Request`:

```json
{"errors": [{"type": "missing", "loc": ["body", "name"], "msg": "Field required"}]}
```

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

Override `check_access()` to reject requests before their data is read and validated, for example in a common parent
of your views. It isn't called for methods which the view doesn't have, the response to them is `405 Method Not Allowed`.

```python
from aiohttp import web

from aiohttp_docs import TypedView


class AuthorizedView(TypedView):
    async def check_access(self) -> None:
        if self.request.headers.get("Authorization") != "Bearer secret":
            raise web.HTTPUnauthorized
```

It doesn't affect the documentation, describe `security` in `@docs()` or `setup_docs()`.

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
from pydantic import BaseModel

from aiohttp_docs import Response, TypedView, docs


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

from pydantic import BaseModel

from aiohttp_docs import Response, Responses, TypedView


class ErrorResponse(BaseModel):
    message: str


class MyBaseView(TypedView):
    @classmethod
    def get_invalid_request_responses(cls) -> Responses:
        return {HTTPStatus.UNPROCESSABLE_ENTITY: Response(model=ErrorResponse, description="Invalid data")}
```

To change the response of one method, describe it in `response_models` of `@docs()`.

#### Dependency injection in `TypedView`

`InjectableTypedView` is `TypedView` whose `__init__` receives services, repositories and clients from
[aiohttp-di](https://pypi.org/project/aiohttp-di/). It requires the `di` extra: `pip install aiohttp-docs[di]`.

```python
from aiohttp import web
from aiohttp_di import provide, validate_views
from pydantic import BaseModel

from aiohttp_docs import Info, setup_docs
from aiohttp_docs.di import InjectableTypedView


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


### Deprecating endpoints

Mark an endpoint as deprecated explicitly via the decorator or by using the standard `@deprecated` decorator from `warnings`.

```python
from http import HTTPStatus
from warnings import deprecated

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import Info, docs, setup_docs


class LegacyResponse(BaseModel):
    status: str


@docs(
    tags=["Legacy"],
    deprecated=True,  # this will mark the API method as deprecated only for the documentation
    response_models={HTTPStatus.OK: LegacyResponse},
)
async def old_endpoint(_: web.Request) -> web.Response:
    return web.json_response({"status": "old"})


@deprecated(
    "Use /v2/resource instead"
)  # this will mark the function as deprecated, and it will be reflected in the documentation too
@docs(
    tags=["Legacy"],
    response_models={HTTPStatus.OK: LegacyResponse},
)
async def another_old_endpoint(_: web.Request) -> web.Response:
    return web.json_response({"status": "very old"})


def main() -> None:
    app = web.Application()
    app.add_routes(
        [
            web.get("/one", old_endpoint, allow_head=False),
            web.get("/two", another_old_endpoint, allow_head=False),
        ],
    )
    setup_docs(app, info=Info(title="My API", version="0.1.0"))
    web.run_app(app)


if __name__ == "__main__":
    main()
```


### Servers, tags and external documentation

`servers`, `tags` and `external_docs` in `setup_docs()` describe the whole API. An endpoint can have its own
`external_docs` too.

```python
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import ExternalDocumentation, Info, Server, ServerVariable, Tag, docs, setup_docs


class Order(BaseModel):
    id: int


@docs(
    tags=["Orders"],
    summary="Get the last order",
    external_docs=ExternalDocumentation(url="https://example.com/guide/last-order"),
    response_models={HTTPStatus.OK: Order},
)
async def last_order(_: web.Request) -> web.Response:
    return web.json_response({"id": 1})


def main() -> None:
    app = web.Application()
    app.router.add_get("/orders/last", last_order, allow_head=False)
    setup_docs(
        app,
        info=Info(title="My API", version="0.1.0"),
        servers=[
            Server(url="/", description="Current server"),
            Server(
                url="https://{region}.example.com",
                variables={"region": ServerVariable(default="eu", enum=["eu", "us"])},
            ),
        ],
        tags=[
            Tag(name="Shop", description="Everything about the shop"),
            Tag(
                name="Orders",
                description="Orders of users, **Markdown** is supported",
                external_docs=ExternalDocumentation(url="https://example.com/guide/orders"),
                parent="Shop",
            ),
        ],
        external_docs=ExternalDocumentation(url="https://example.com/guide", description="User guide"),
    )
    web.run_app(app)


if __name__ == "__main__":
    main()
```

The order of `tags` is kept. Endpoints can use tags which are not listed there, they just have no description.
Names of tags must be unique, and a `parent` must be in the list, otherwise the app fails on startup.


### Reusable components

Schemas of Pydantic models are shared between endpoints automatically. To share something else, describe it in
`components`, and refer to it with `Reference`:

| `Components` | Where to use `Reference` |
|---|---|
| `responses` | `response_models={404: Reference(...)}` |
| `request_bodies` | `body_model=Reference(...)` |
| `parameters` | `parameters=[Reference(...)]`, they are added to the ones from `path_model`, `query_model`, etc. |
| `headers` | `Response(headers={"X-Total-Count": Reference(...)})` |
| `examples` | `Field(examples=[Reference(...)])` of parameters, `examples` of `Parameter` and `Header` |
| `links` | `Response(links={"GetUser": Reference(...)})` |
| `callbacks` | `callbacks={"orderPaid": Reference(...)}` |
| `schemas` | JSON schemas written by hand: `{"$ref": "#/components/schemas/..."}` in other schemas |

```python
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import Components, Header, Info, Reference, Response, docs, setup_docs


class User(BaseModel):
    id: int


class ErrorResponse(BaseModel):
    error_message: str


@docs(
    summary="Get current user",
    response_models={
        HTTPStatus.OK: Response(
            model=User,
            headers={"X-Rate-Limit": Reference(ref="#/components/headers/RateLimit")},
        ),
        HTTPStatus.NOT_FOUND: Reference(ref="#/components/responses/NotFound"),
    },
)
async def users_me(_: web.Request) -> web.Response:
    return web.json_response({"id": 1}, headers={"X-Rate-Limit": "100"})


def main() -> None:
    app = web.Application()
    app.router.add_get("/users/me", users_me, allow_head=False)
    setup_docs(
        app,
        info=Info(title="My API", version="0.1.0"),
        components=Components(
            responses={"NotFound": Response(model=ErrorResponse, description="Object not found")},
            headers={"RateLimit": Header(description="Requests per minute", schema_={"type": "integer"})},
        ),
    )
    web.run_app(app)


if __name__ == "__main__":
    main()
```

If a `Reference` points to a component which is not defined, the app fails on startup. `$ref` to
`#/components/schemas/...` is checked too: in `schemas`, in `schema_` of `Parameter` and `Header`, and in
`json_schema_extra` of Pydantic models. Keep in mind when you refer to a Pydantic model this way:

- the model must be a request body, a response, or a part of another documented model, otherwise it is not in the
  specification
- if its request and response schemas differ, it is available as `Model-Input` and `Model-Output`, and not as `Model`

References to other documents are not checked. Security schemes are not a part of `Components`, pass them in
`security_schemes`.


### Links between endpoints

A `Link` tells how to use a response of one endpoint in a request to another one. Give the target endpoint an
`operation_id`, and list the links in the response:

```python
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import Info, Link, Response, docs, setup_docs


class UserPath(BaseModel):
    user_id: int


class User(BaseModel):
    id: int


@docs(
    summary="Create a user",
    response_models={
        HTTPStatus.CREATED: Response(
            model=User,
            links={
                "GetUser": Link(
                    operation_id="getUser",
                    parameters={"user_id": "$response.body#/id"},  # `id` from the response is `user_id` in the path
                ),
            },
        ),
    },
)
async def create_user(_: web.Request) -> web.Response:
    return web.json_response({"id": 1}, status=HTTPStatus.CREATED)


@docs(
    summary="Get a user",
    operation_id="getUser",
    path_model=UserPath,
    response_models={HTTPStatus.OK: User},
)
async def get_user(request: web.Request) -> web.Response:
    return web.json_response({"id": int(request.match_info["user_id"])})


def main() -> None:
    app = web.Application()
    app.router.add_post("/users", create_user)
    app.router.add_get("/users/{user_id}", get_user, allow_head=False)
    setup_docs(app, info=Info(title="My API", version="0.1.0"))
    web.run_app(app)


if __name__ == "__main__":
    main()
```

Instead of `operation_id` a link can have `operation_ref`, e.g. `#/paths/~1users~1{user_id}/get` (`~1` is `/`), or a URI
of an operation in another document.

The app fails on startup if a link points to an operation which doesn't exist, or if an `operation_id` is not unique.
So don't set it for a handler which is used in several routes, or in a route with any method (`*`). `HEAD`, which aiohttp
adds to `GET` routes, is not a problem: it has no `operationId` in the specification.


### Callbacks and webhooks

These are requests which your server sends to its clients:

- `Callback` is a result of a request to your API, pass it in `callbacks` of `@docs()`. Its `url` is usually
  an [expression](https://spec.openapis.org/oas/v3.2.1#runtime-expressions) with data of this request
- `Webhook` is sent on its own, pass it in `webhooks` of `setup_docs()`

They have no handlers, so describe them in `endpoint`, it has the same fields as `@docs()`. The default `method` is `POST`.

```python
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import ApiEndpoint, Callback, Info, Response, Webhook, docs, setup_docs


class OrderRequest(BaseModel):
    item_id: int
    callback_url: str


class Order(BaseModel):
    id: int


class Item(BaseModel):
    id: int
    title: str


@docs(
    summary="Create an order",
    body_model=OrderRequest,
    response_models={HTTPStatus.CREATED: Order},
    callbacks={
        "orderPaid": Callback(
            url="{$request.body#/callback_url}",
            endpoint=ApiEndpoint(
                summary="Order is paid",
                body_model=Order,
                response_models={HTTPStatus.NO_CONTENT: Response(description="Notification received")},
            ),
        ),
    },
)
async def create_order(_: web.Request) -> web.Response:
    return web.json_response({"id": 1}, status=HTTPStatus.CREATED)


def main() -> None:
    app = web.Application()
    app.router.add_post("/orders", create_order)
    setup_docs(
        app,
        info=Info(title="My API", version="0.1.0"),
        webhooks=[
            Webhook(
                name="itemAdded",
                endpoint=ApiEndpoint(
                    summary="New item in the shop",
                    body_model=Item,
                    response_models={HTTPStatus.NO_CONTENT: Response(description="Notification received")},
                ),
            ),
        ],
    )
    web.run_app(app)


if __name__ == "__main__":
    main()
```

#### Security of callbacks and webhooks

According to OpenAPI, the global `security` of `setup_docs()` is applied to callbacks and webhooks too: the documentation
says that your server sends the same credentials to its clients. Usually it doesn't, so pass `security=[]`,
or describe another scheme:

```python
from aiohttp import web

from aiohttp_docs import ApiEndpoint, Info, SecurityScheme, SecuritySchemeIn, SecuritySchemeType, Webhook, setup_docs


def main() -> None:
    app = web.Application()
    setup_docs(
        app,
        info=Info(title="My API", version="0.1.0"),
        security_schemes={
            "Bearer": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer"),
            "Signature": SecurityScheme(
                type=SecuritySchemeType.API_KEY,
                location=SecuritySchemeIn.HEADER,
                name="X-Signature",
            ),
        },
        security=[{"Bearer": []}],  # for requests to the API
        webhooks=[
            Webhook(name="itemAdded", endpoint=ApiEndpoint(summary="Without authorization", security=[])),
            Webhook(name="itemSold", endpoint=ApiEndpoint(summary="Signed", security=[{"Signature": []}])),
        ],
    )
    web.run_app(app)


if __name__ == "__main__":
    main()
```

This only describes the requests: the library doesn't send them.


### Authorization (OAuth2)

Describe security schemes in `security_schemes`, and list the required ones in `security`.
Each type of a scheme has its own required fields, `SecurityScheme` raises `ValidationError` without them:

| `type` | Required fields |
|---|---|
| `SecuritySchemeType.API_KEY` | `name`, `location` |
| `SecuritySchemeType.HTTP` | `scheme` |
| `SecuritySchemeType.MUTUAL_TLS` | |
| `SecuritySchemeType.OAUTH2` | `flows` |
| `SecuritySchemeType.OPEN_ID_CONNECT` | `open_id_connect_url` |

For OAuth2 pass `flows` with one or more flows: `implicit`, `password`, `client_credentials`, `authorization_code`,
`device_authorization`.

```python
from aiohttp import web

from aiohttp_docs import (
    Info,
    OAuthAuthorizationCodeFlow,
    OAuthFlows,
    SecurityScheme,
    SecuritySchemeType,
    setup_docs,
)


def main() -> None:
    app = web.Application()
    setup_docs(
        app,
        info=Info(title="My API", version="0.1.0"),
        security_schemes={
            "OAuth2": SecurityScheme(
                type=SecuritySchemeType.OAUTH2,
                flows=OAuthFlows(
                    authorization_code=OAuthAuthorizationCodeFlow(
                        authorization_url="https://auth.example.com/authorize",
                        token_url="https://auth.example.com/token",
                        scopes={"users:read": "Read users"},
                    ),
                ),
            ),
        },
        security=[{"OAuth2": ["users:read"]}],
    )
    web.run_app(app)


if __name__ == "__main__":
    main()
```

For the `implicit` and `authorization_code` flows to work in Swagger UI, allow this redirect URL in your OAuth2 provider:
`https://<your-host>/static/swagger/oauth2-redirect.html` (it depends on `static_url_path`).


### Security of individual endpoints

`security` in `setup_docs()` applies to all endpoints. Pass `security` to `@docs()` to override it for one endpoint:

- `security=[]` — the endpoint is public
- `security=[{"Bearer": []}, {"Cookie": []}]` — any of the schemes is enough
- `security=[{"Bearer": [], "Cookie": []}]` — all schemes are required
- `security=[{}, {"Bearer": []}]` — authorization is optional

```python
from http import HTTPStatus

from aiohttp import web
from pydantic import BaseModel

from aiohttp_docs import Info, SecurityScheme, SecuritySchemeType, docs, setup_docs


class Status(BaseModel):
    status: str


@docs(
    summary="Health check",
    security=[],  # public, the global security is not applied
    response_models={HTTPStatus.OK: Status},
)
async def health(_: web.Request) -> web.Response:
    return web.json_response({"status": "ok"})


@docs(
    summary="Account status",  # the global security is applied
    response_models={HTTPStatus.OK: Status},
)
async def account_status(_: web.Request) -> web.Response:
    return web.json_response({"status": "active"})


def main() -> None:
    app = web.Application()
    app.router.add_get("/health", health, allow_head=False)
    app.router.add_get("/account/status", account_status, allow_head=False)
    setup_docs(
        app,
        info=Info(title="My API", version="0.1.0"),
        security_schemes={"Bearer": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer")},
        security=[{"Bearer": []}],
    )
    web.run_app(app)


if __name__ == "__main__":
    main()
```

All scheme names must be defined in `security_schemes`, otherwise the app fails on startup.

This only describes the API: the library doesn't check authorization, do it in your handlers or middlewares.


### Disabling docs in production

Pass `enabled=False` to `setup_docs()` to skip registration entirely.

```python
import os

from aiohttp import web
from aiohttp_docs import Info, setup_docs


def main():
    app = web.Application()

    # disable docs for production
    # `/api/openapi.json`, `/api/docs` and `/static/swagger` will return 404 Not Found
    setup_docs(
        app,
        info=Info(title="My API", version="0.1.0"),
        enabled=os.getenv("ENVIRONMENT", "") != "PRODUCTION",
    )

    web.run_app(app)


if __name__ == "__main__":
    main()
```


## Documentation

OpenAPI Specification: https://github.com/OAI/OpenAPI-Specification/blob/main/versions/3.2.1.md
