from typing import Any

import pytest
from aiohttp import web

from aiohttp_docs import ApiEndpoint, Callback, Components, Info, Parameter, ParameterType, Reference, setup_docs
from tests.handlers import make_handler
from tests.models import AliasedPathParams, NullExampleParams, PathParams, QueryParams
from tests.spec_loader import SpecLoader
from tests.typed_views import StatusView


async def test_query_parameters(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", make_handler(query_model=QueryParams)))

    parameters = {p["name"]: p for p in spec["paths"]["/"]["get"]["parameters"]}
    assert list(parameters) == ["from", "validation-alias", "first", "serialization", "color", "limit"]
    assert parameters["from"] == {
        "name": "from",
        "in": "query",
        "required": True,
        "description": "Start",
        "deprecated": False,
        "examples": {"2020-01-01": {"value": "2020-01-01"}},
        "schema": {"title": "From", "type": "string", "format": "date"},
    }
    assert parameters["limit"]["required"] is False
    assert parameters["limit"]["examples"] == {"0": {"value": 0}, "20": {"value": 20}, "20 (3)": {"value": 20}}


async def test_parameter_model_is_not_in_components(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", make_handler(query_model=QueryParams)))

    assert set(spec["components"]["schemas"]) == {"Color", "Simple"}


async def test_model_used_for_both_query_and_body(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.post("/", make_handler(query_model=QueryParams, body_model=QueryParams)))

    assert spec["components"]["schemas"]["QueryParams"]["properties"]["from"]["description"] == "Start"


async def test_path_parameter_is_always_required(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get(r"/{id:\d+}", make_handler(path_model=PathParams)))

    (parameter,) = spec["paths"]["/{id}"]["get"]["parameters"]
    assert parameter["in"] == "path"
    assert parameter["required"] is True


async def test_null_example_is_rendered(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", make_handler(query_model=NullExampleParams)))

    (parameter,) = spec["paths"]["/"]["get"]["parameters"]
    assert parameter["examples"] == {
        "Example 1": {"value": None},
        "No name": {"summary": "No name", "value": None},
        "External": {"summary": "External", "externalValue": "https://example.com/name.json"},
        "Only summary": {"summary": "Only summary"},
    }


def get_path_parameter(name: str) -> dict[str, Any]:
    return {"name": name, "in": "path", "required": True, "schema": {"type": "string"}}


async def test_missing_path_parameters(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.get(r"/{group}/{id:\d+}/{tail:.*}", make_handler(path_model=PathParams, query_model=PathParams)),
        web.route("PURGE", "/items/{item_id}", make_handler()),
        web.view("/users/{user_id}", StatusView),
    )

    parameters = spec["paths"]["/{group}/{id}/{tail}"]["get"]["parameters"]
    assert [(p["in"], p["name"]) for p in parameters] == [
        ("path", "group"),
        ("path", "tail"),
        ("path", "id"),
        ("query", "id"),
    ]
    assert parameters[0] == get_path_parameter("group")
    assert parameters[2]["schema"]["type"] == "integer"
    purge = spec["paths"]["/items/{item_id}"]["additionalOperations"]["PURGE"]
    assert purge["parameters"] == [get_path_parameter("item_id")]
    view = spec["paths"]["/users/{user_id}"]
    assert view["get"]["parameters"][0]["schema"]["type"] == "integer"
    assert view["post"]["parameters"] == [get_path_parameter("user_id")]


async def test_path_parameter_with_the_name_of_another_one(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/{id}", make_handler(query_model=PathParams)))

    parameters = spec["paths"]["/{id}"]["get"]["parameters"]
    assert [(p["in"], p["name"]) for p in parameters] == [("path", "id"), ("query", "id")]


async def test_missing_path_parameters_with_references(load_spec: SpecLoader) -> None:
    known = Reference(ref="#/components/parameters/UserId")
    external = Reference(ref="https://example.com/shared.json#/components/parameters/Id")
    spec = await load_spec(
        web.get("/{user_id}/{id}", make_handler(parameters=[known])),
        web.post("/{user_id}/{id}", make_handler(parameters=[external])),
        components=Components(
            parameters={"UserId": Parameter(name="user_id", location=ParameterType.PATH, required=True)},
        ),
    )

    path_item = spec["paths"]["/{user_id}/{id}"]
    assert path_item["get"]["parameters"] == [get_path_parameter("id"), {"$ref": known.ref}]
    assert path_item["post"]["parameters"] == [{"$ref": external.ref}]


async def test_expressions_in_callbacks_are_not_path_parameters(load_spec: SpecLoader) -> None:
    callback = Callback(url="{$request.body#/url}", endpoint=ApiEndpoint(summary="Paid"))
    spec = await load_spec(web.post("/{id}", make_handler(callbacks={"paid": callback})))

    operation = spec["paths"]["/{id}"]["post"]
    assert operation["parameters"] == [get_path_parameter("id")]
    assert operation["callbacks"]["paid"][callback.url]["post"] == {"summary": "Paid"}


@pytest.mark.parametrize("names", [["userId", "item"], ["user_id", "item_id"]])
async def test_path_parameter_has_the_name_from_the_path(load_spec: SpecLoader, names: list[str]) -> None:
    path = "".join(f"/{{{name}}}" for name in names)
    spec = await load_spec(web.get(path, make_handler(path_model=AliasedPathParams)))

    parameters = spec["paths"][path]["get"]["parameters"]
    assert [p["name"] for p in parameters] == names
    assert {p["schema"]["type"] for p in parameters} == {"integer"}


@pytest.mark.parametrize(
    "docs",
    [
        {"path_model": PathParams},
        {"parameters": [Parameter(name="id", location=ParameterType.PATH, required=True)]},
        {"parameters": [Reference(ref="#/components/parameters/Id")]},
    ],
)
async def test_path_parameter_not_in_path(docs: ApiEndpoint) -> None:
    app = web.Application()
    app.router.add_post("/users/{user_id}", make_handler(**docs))
    app.router.add_delete("/", make_handler(**docs))
    app.router.add_get("/{id}", make_handler(**docs))
    components = Components(parameters={"Id": Parameter(name="id", location=ParameterType.PATH, required=True)})
    setup_docs(app, info=Info(title="Test", version="1"), components=components)

    with pytest.raises(ValueError, match=r"not in the path: POST /users/\{user_id\}: id; DELETE /: id$"):
        await web.AppRunner(app).setup()


async def test_typed_view_path_parameter_not_in_path() -> None:
    app = web.Application()
    app.router.add_view("/users/{id}", StatusView)
    setup_docs(app, info=Info(title="Test", version="1"))

    with pytest.raises(ValueError, match=r"not in the path: GET /users/\{id\}: user_id$"):
        await web.AppRunner(app).setup()
