from typing import Any

import pytest
from aiohttp import web

from aiohttp_docs import Info, TypedView, docs, setup_docs
from tests.spec_loader import SpecLoader
from tests.typed_views import (
    AnnotatedView,
    BrokenInvalidRequestView,
    ChildView,
    CustomInvalidRequestView,
    DocumentedView,
    InvalidRequestView,
    NoInvalidRequestView,
)

SIMPLE = {"$ref": "#/components/schemas/Simple"}
ALIASED = {"$ref": "#/components/schemas/Aliased"}
CUSTOM_ERROR = {"$ref": "#/components/schemas/CustomError"}
INVALID = {"$ref": "#/components/schemas/ValidationErrorResponse"}


def get_schemas(operation: dict[str, Any]) -> dict[str, Any]:
    """Return schemas of responses by their statuses."""
    return {
        status: response["content"]["application/json"]["schema"] if "content" in response else None
        for status, response in operation.get("responses", {}).items()
    }


@pytest.fixture
async def operations(load_spec: SpecLoader) -> dict[str, Any]:
    spec = await load_spec(web.view("/{user_id}", AnnotatedView))
    return spec["paths"]["/{user_id}"]


async def test_parameters(operations: dict[str, Any]) -> None:
    assert operations["get"]["description"] == "Return something."
    assert "requestBody" not in operations["get"]
    assert [(item["in"], item["name"], item["required"]) for item in operations["get"]["parameters"]] == [
        ("path", "user_id", True),
        ("query", "name", False),
        ("query", "created_after", False),
        ("query", "ids", False),
        ("query", "color", False),
        ("query", "tag", False),
        ("header", "X-Request-Id", True),
        ("header", "x-version", False),
        ("header", "accept", False),
        ("cookie", "theme", False),
    ]


async def test_body(operations: dict[str, Any]) -> None:
    assert operations["post"]["requestBody"] == {
        "required": True,
        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/UserBody"}}},
    }
    assert operations["post"]["parameters"] == [  # it is in the path, but the method doesn't ask for it
        {"name": "user_id", "in": "path", "required": True, "schema": {"type": "string"}},
    ]


@pytest.mark.parametrize(
    ("method", "expected"),
    [
        ("get", {"200": SIMPLE, "400": INVALID}),
        ("post", {"201": SIMPLE, "400": INVALID}),
        ("put", {"200": SIMPLE, "409": ALIASED}),
        (
            "patch",
            {
                "200": {"anyOf": [SIMPLE, ALIASED]},
                "202": {"anyOf": [SIMPLE, ALIASED]},
                "203": {"anyOf": [SIMPLE, ALIASED]},
            },
        ),
        ("delete", {}),
        ("options", {}),
        ("head", {}),
    ],
)
async def test_responses(operations: dict[str, Any], method: str, expected: dict[str, Any]) -> None:
    assert get_schemas(operations[method]) == expected


async def test_not_allowed_methods_are_not_documented(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.view("/child/{user_id}", ChildView),
        web.route("PURGE", "/purge", AnnotatedView),
    )

    assert set(spec["paths"]) == {"/child/{user_id}"}
    assert set(spec["paths"]["/child/{user_id}"]) == {"get", "post", "put", "patch"}


async def test_docs_decorator_is_merged_with_annotations(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.view("/{user_id}", DocumentedView))
    operations = spec["paths"]["/{user_id}"]

    assert operations["get"]["tags"] == ["Users"]
    assert [item["name"] for item in operations["get"]["parameters"]] == ["user_id"]
    assert get_schemas(operations["get"]) == {"200": SIMPLE, "400": INVALID}

    assert operations["post"]["requestBody"]["content"]["application/json"]["schema"] == SIMPLE
    assert get_schemas(operations["post"]) == {"200": ALIASED, "201": SIMPLE, "400": INVALID, "404": None}
    assert {status: response["description"] for status, response in operations["post"]["responses"].items()} == {
        "200": "OK",
        "201": "New user",
        "400": "Bad Request",
        "404": "No user",
    }
    assert "UserBody" not in spec["components"]["schemas"]


@pytest.mark.parametrize(
    ("view", "expected"),
    [
        (
            InvalidRequestView,
            {
                "get": {"200": SIMPLE, "400": INVALID},
                "post": {"200": SIMPLE, "400": {"anyOf": [ALIASED, INVALID]}},
                "put": {"200": SIMPLE, "400": INVALID},
                "patch": {"200": SIMPLE, "400": CUSTOM_ERROR},
                "delete": {"200": SIMPLE},
            },
        ),
        (
            CustomInvalidRequestView,
            {
                "get": {"200": SIMPLE, "422": CUSTOM_ERROR},
                "post": {"200": SIMPLE, "400": ALIASED, "422": CUSTOM_ERROR},
                "put": {"200": SIMPLE, "400": None, "422": CUSTOM_ERROR},
                "patch": {"200": SIMPLE, "400": CUSTOM_ERROR, "422": CUSTOM_ERROR},
                "delete": {"200": SIMPLE},
            },
        ),
        (
            NoInvalidRequestView,
            {
                "get": {"200": SIMPLE},
                "post": {"200": SIMPLE, "400": ALIASED},
                "put": {"200": SIMPLE, "400": None},
                "patch": {"200": SIMPLE, "400": CUSTOM_ERROR},
                "delete": {"200": SIMPLE},
            },
        ),
    ],
)
async def test_invalid_request_responses(
    load_spec: SpecLoader,
    view: type[TypedView],
    expected: dict[str, Any],
) -> None:
    spec = await load_spec(web.view("/{user_id}", view))
    operations = spec["paths"]["/{user_id}"]

    assert {method: get_schemas(operation) for method, operation in operations.items()} == expected


async def test_descriptions_of_invalid_request_responses(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.view("/a/{user_id}", InvalidRequestView), web.view("/b/{user_id}", CustomInvalidRequestView)
    )

    assert spec["paths"]["/a/{user_id}"]["put"]["responses"]["400"]["description"] == "Wrong ID"
    assert spec["paths"]["/b/{user_id}"]["get"]["responses"]["422"]["description"] == "Invalid"


async def test_unknown_field_of_invalid_request_response() -> None:
    app = web.Application()
    app.router.add_view("/{user_id}", BrokenInvalidRequestView)
    setup_docs(app, info=Info(title="Test", version="1"))

    with pytest.raises(TypeError, match="Response for status 400 got unknown fields: desc"):
        await web.AppRunner(app).setup()


async def test_docs_without_responses(load_spec: SpecLoader) -> None:
    @docs(summary="No responses")
    async def handler(_: web.Request) -> web.Response: ...

    spec = await load_spec(web.post("/", handler))

    assert spec["paths"]["/"]["post"] == {"summary": "No responses"}
