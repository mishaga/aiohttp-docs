from typing import Any

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient
from pytest_aiohttp.plugin import AiohttpClient

from aiohttp_docs import HandlerArgument, InvalidRequestError, TypedView
from aiohttp_docs._error_models import ValidationErrorResponse
from tests.middlewares import invalid_request_middleware
from tests.models import Simple
from tests.typed_views import BrokenView, ChildView, EchoView, FilterView, ProtectedView, StatusView

REQUEST_ID = {"x-request-ID": "7"}


@pytest.fixture
async def client(aiohttp_client: AiohttpClient) -> TestClient:
    app = web.Application()
    app.router.add_view("/users/{user_id}", EchoView)
    app.router.add_view("/child/{user_id}", ChildView)
    app.router.add_view("/status/{user_id}", StatusView)
    app.router.add_view("/filter", FilterView)
    app.router.add_view("/broken", BrokenView)
    app.router.add_view("/protected", ProtectedView)
    return await aiohttp_client(app)


async def test_all_arguments(client: TestClient) -> None:
    response = await client.post(
        "/users/5",
        json={"name": "John"},
        headers={**REQUEST_ID, "Cookie": "theme=blue; other=1"},
    )

    assert response.status == 200
    assert response.content_type == "application/json"
    assert await response.json() == {
        "path": {"user_id": 5},
        "query": None,
        "header": {"X-Request-Id": 7, "x-version": [], "accept": "*/*"},
        "cookie": {"theme": "blue"},
        "body": {"name": "John"},
    }


async def test_default_values(client: TestClient) -> None:
    query = (await (await client.get("/users/5")).json())["query"]

    assert query == {"name": None, "created_after": None, "ids": [], "color": [], "tags": None}


@pytest.mark.parametrize(
    ("params", "field", "expected"),
    [
        ("created_after=2025-01-01T00:00:00Z", "created_after", "2025-01-01T00:00:00Z"),
        ("name=a&name=b", "name", "a"),
        ("ids=1", "ids", [1]),
        ("ids=1&ids=2", "ids", [1, 2]),
        ("color=red&color=red", "color", ["red"]),
        ("label=a&label=b", "tags", ["a", "b"]),
    ],
)
async def test_query(client: TestClient, params: str, field: str, expected: Any) -> None:  # noqa: ANN401
    response = await client.get(f"/users/5?{params}")

    assert response.status == 200
    assert (await response.json())["query"][field] == expected


@pytest.mark.parametrize(
    ("params", "field", "expected"),
    [
        ("json_ids=[1,2]", "json_ids", [1, 2]),
        ("optional_json_ids=[1,2]", "optional_json_ids", [1, 2]),
        ("numbers=1", "numbers", [1]),
        ("numbers=1&numbers=2", "numbers", [1, 2]),
    ],
)
async def test_query_with_special_collections(
    client: TestClient,
    *,
    params: str,
    field: str,
    expected: list[int],
) -> None:
    response = await client.get(f"/filter?{params}")

    assert response.status == 200, await response.text()
    assert (await response.json())[field] == expected


async def test_flag_is_one_value(client: TestClient) -> None:
    response = await client.get("/filter?permission=2")

    assert response.status == 200, await response.text()
    assert (await response.json())["permission"] == 2


async def test_repeated_headers(client: TestClient) -> None:
    headers = [*REQUEST_ID.items(), ("X-Version", "1, 2"), ("X-Version", "3")]
    response = await client.patch("/users/5", headers=headers)

    assert (await response.json())["header"]["x-version"] == [1, 2, 3]


async def test_root_model(client: TestClient) -> None:
    response = await client.put("/users/5", json=[{"name": "John"}])

    assert await response.json() == [{"name": "John"}]


@pytest.mark.parametrize(
    ("method", "url", "status", "expected"),
    [
        ("GET", "/status/5", 200, {"id": 5}),
        ("GET", "/status/0", 404, {"createdAt": 1}),
        ("POST", "/status/5", 201, {"id": 1}),
    ],
)
async def test_model_with_status(
    client: TestClient,
    *,
    method: str,
    url: str,
    status: int,
    expected: dict[str, int],
) -> None:
    response = await client.request(method, url)

    assert response.status == status
    assert response.content_type == "application/json"
    assert await response.json() == expected


async def test_web_response(client: TestClient) -> None:
    assert (await client.delete("/users/5", data=b"not json")).status == 204


@pytest.mark.parametrize(
    ("method", "url", "params", "loc"),
    [
        ("POST", "/users/abc", {"json": {"name": "John"}, "headers": REQUEST_ID}, ["path", "user_id"]),
        ("GET", "/users/5?ids=1&ids=a", {}, ["query", "ids", 1]),
        ("GET", "/users/5?unknown=1", {}, ["query", "unknown"]),
        ("POST", "/users/5", {"json": {"name": "John"}}, ["header", "X-Request-Id"]),
        ("POST", "/users/5", {"headers": {**REQUEST_ID, "Cookie": "theme=secret"}}, ["cookie", "theme"]),
        ("POST", "/users/5", {"json": {"name": "J"}, "headers": REQUEST_ID}, ["body", "name"]),
        ("POST", "/users/5", {"data": b"{", "headers": {**REQUEST_ID, "Content-Type": "application/json"}}, ["body"]),
        ("POST", "/users/5", {"headers": REQUEST_ID}, ["body"]),
        ("POST", "/users/5", {"headers": {**REQUEST_ID, "Content-Type": "text/plain"}}, ["body"]),  # no body
    ],
)
async def test_invalid_request(
    client: TestClient,
    *,
    method: str,
    url: str,
    params: dict[str, Any],
    loc: list[str | int],
) -> None:
    response = await client.request(method, url, **params)

    assert response.status == 400
    assert response.content_type == "application/json"
    (error,) = (await response.json())["errors"]
    assert error.keys() == {"loc", "msg", "type"}
    assert error["loc"] == loc
    assert "secret" not in await response.text()
    ValidationErrorResponse.model_validate_json(await response.read(), strict=True, extra="forbid")


@pytest.mark.parametrize(
    ("content_type", "status"),
    [
        ("application/json", 200),
        ("Application/JSON; charset=utf-8", 200),
        ("application/merge-patch+json", 200),
        ("text/plain", 415),  # a browser sends the next ones from a page of another site, cookies included
        ("application/x-www-form-urlencoded", 415),
        ("multipart/form-data; boundary=x", 415),
        (None, 415),
        ("text/json", 415),
        ("application/jsonp", 415),
    ],
)
async def test_body_content_type(client: TestClient, content_type: str | None, status: int) -> None:
    response = await client.put(
        "/users/5",
        data=b'[{"name": "John"}]',
        headers={"Content-Type": content_type} if content_type else {},
        skip_auto_headers=["Content-Type"],
    )

    assert response.status == status
    if status == 415:
        assert await response.text() == "Content-Type of the request must be application/json"


@pytest.mark.parametrize(
    ("url", "body", "argument", "loc"),
    [
        ("/users/abc", {"name": "John"}, HandlerArgument.PATH, ["user_id"]),
        ("/users/5", {"name": "J"}, HandlerArgument.BODY, ["name"]),
    ],
)
async def test_invalid_request_in_middleware(
    aiohttp_client: AiohttpClient,
    *,
    url: str,
    body: dict[str, str],
    argument: HandlerArgument,
    loc: list[str],
) -> None:
    app = web.Application(middlewares=[invalid_request_middleware])
    app.router.add_view("/users/{user_id}", EchoView)
    client = await aiohttp_client(app)

    response = await client.post(url, json=body, headers=REQUEST_ID)

    assert response.status == 422
    assert await response.json() == {"argument": argument, "loc": loc}


def test_invalid_request_error_is_bad_request() -> None:
    assert issubclass(InvalidRequestError, web.HTTPBadRequest)  # middlewares which catch it keep working


@pytest.mark.parametrize(
    ("method", "headers", "body", "status"),
    [
        ("POST", {}, {"name": "John"}, 401),
        ("POST", {}, {}, 401),  # access is checked before validation
        ("GET", {}, {}, 405),  # and after the method
        ("POST", {"Authorization": "1"}, {}, 400),
        ("POST", {"Authorization": "1"}, {"name": "John"}, 200),
    ],
)
async def test_check_access(
    client: TestClient,
    *,
    method: str,
    headers: dict[str, str],
    body: dict[str, str],
    status: int,
) -> None:
    response = await client.request(method, "/protected", headers=headers, json=body)

    assert response.status == status


async def test_method_not_allowed(client: TestClient) -> None:
    response = await client.options("/users/5")

    assert response.status == 405
    assert response.headers["Allow"] == "DELETE,GET,PATCH,POST,PUT"


async def test_inheritance(client: TestClient) -> None:
    assert (await client.get("/child/5?ids=1")).status == 200
    assert (await client.delete("/child/5")).status == 405
    assert await (await client.put("/child/5")).json() == {"createdAt": 1}


async def test_docs_decorator(client: TestClient) -> None:
    assert await (await client.patch("/child/5")).json() == {"id": 5}


@pytest.mark.parametrize("method", ["GET", "POST", "PUT", "PATCH", "DELETE"])
async def test_handler_mistakes_are_server_errors(client: TestClient, method: str) -> None:
    assert (await client.request(method, "/broken")).status == 500


def test_unknown_argument() -> None:
    with pytest.raises(TypeError, match=r"`qeury` of .*get\(\) is unknown\. Allowed arguments: path, query, header"):

        class _View(TypedView):
            async def get(self, qeury: Simple) -> Simple: ...


def test_argument_without_model() -> None:
    with pytest.raises(TypeError, match=r"`query` of .* must be annotated with a Pydantic model"):

        class _View(TypedView):
            async def get(self, query) -> Simple: ...  # noqa: ANN001

    with pytest.raises(TypeError, match=r"`body` of .* must be annotated with a Pydantic model"):

        class _OtherView(TypedView):
            async def post(self, body: dict) -> Simple: ...


def test_positional_argument() -> None:
    with pytest.raises(TypeError, match=r"`query` of .* must accept a keyword"):

        class _View(TypedView):
            async def get(self, query: Simple, /) -> Simple: ...
