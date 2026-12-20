import re
from typing import Any

import pytest
from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import (
    Components,
    Example,
    Header,
    Info,
    Parameter,
    ParameterType,
    Reference,
    RequestBody,
    Response,
    setup_docs,
)
from tests.handlers import make_handler
from tests.models import ReferencedExampleParams, Simple, WithComputedField
from tests.spec_loader import SpecLoader
from tests.typed_views import ReferencedInvalidRequestView

SIMPLE = {"schema": {"$ref": "#/components/schemas/Simple"}}


def make_parameter(name: str = "page", **fields: Any) -> Parameter:  # noqa: ANN401
    return Parameter(name=name, location=ParameterType.QUERY, required=False, **fields)


async def test_responses(load_spec: SpecLoader) -> None:
    reference = Reference(ref="#/components/responses/NotFound", description="No user")
    spec = await load_spec(
        web.post("/", make_handler(response_models={404: reference})),
        components=Components(
            responses={
                "NotFound": Response(model=Simple, description="Not found"),
                "OnlyModel": Simple,
                "Empty": Response(description=""),
            },
        ),
    )

    assert spec["paths"]["/"]["post"]["responses"] == {
        "404": {"$ref": "#/components/responses/NotFound", "description": "No user"},
    }
    assert spec["components"]["responses"] == {
        "NotFound": {"description": "Not found", "content": {"application/json": SIMPLE}},
        "OnlyModel": {"description": "OnlyModel", "content": {"application/json": SIMPLE}},
        "Empty": {"description": ""},
    }
    assert set(spec["components"]["schemas"]) == {"Simple"}


async def test_request_bodies(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.post("/", make_handler(body_model=Reference(ref="#/components/requestBodies/Simple"))),
        components=Components(
            request_bodies={
                "Simple": Simple,
                "Optional": RequestBody(model=Simple, description="Something", required=False),
            },
        ),
    )

    assert spec["paths"]["/"]["post"]["requestBody"] == {"$ref": "#/components/requestBodies/Simple"}
    assert spec["components"]["requestBodies"] == {
        "Simple": {"required": True, "content": {"application/json": SIMPLE}},
        "Optional": {"required": False, "description": "Something", "content": {"application/json": SIMPLE}},
    }


async def test_body_and_response_components_use_different_schemas(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        components=Components(responses={"User": WithComputedField}, request_bodies={"User": WithComputedField}),
    )

    schemas = {
        section: spec["components"][section]["User"]["content"]["application/json"]["schema"]["$ref"]
        for section in ("responses", "requestBodies")
    }
    assert schemas == {
        "responses": "#/components/schemas/WithComputedField-Output",
        "requestBodies": "#/components/schemas/WithComputedField-Input",
    }


async def test_parameters(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.get(
            "/",
            make_handler(
                query_model=ReferencedExampleParams,
                parameters=[Reference(ref="#/components/parameters/Page"), make_parameter("limit")],
            ),
        ),
        components=Components(
            parameters={"Page": make_parameter(schema_={"type": "integer"})},
            examples={"Red": Example(value="red", summary="Red color")},
        ),
    )

    color, *parameters = spec["paths"]["/"]["get"]["parameters"]
    assert color["examples"] == {"Red": {"$ref": "#/components/examples/Red"}, "green": {"value": "green"}}
    assert parameters == [
        {"$ref": "#/components/parameters/Page"},
        {"name": "limit", "in": "query", "required": False},
    ]
    assert spec["components"]["parameters"] == {
        "Page": {"name": "page", "in": "query", "required": False, "schema": {"type": "integer"}},
    }
    assert spec["components"]["examples"] == {"Red": {"summary": "Red color", "value": "red"}}


async def test_headers(load_spec: SpecLoader) -> None:
    total = Header(description="Number of items", schema_={"type": "integer"})
    headers = {"X-Total": total, "X-Limit": Reference(ref="#/components/headers/Limit")}
    spec = await load_spec(
        web.get("/", make_handler(response_models={200: Response(model=Simple, headers=headers)})),
        components=Components(
            headers={"Limit": Header(required=True, schema_={"type": "integer"})},
            responses={"Page": Response(headers=headers)},
        ),
    )

    expected = {
        "X-Total": {"description": "Number of items", "schema": {"type": "integer"}},
        "X-Limit": {"$ref": "#/components/headers/Limit"},
    }
    assert spec["paths"]["/"]["get"]["responses"]["200"] == {
        "description": "OK",
        "headers": expected,
        "content": {"application/json": SIMPLE},
    }
    assert spec["components"]["responses"]["Page"]["headers"] == expected
    assert spec["components"]["headers"] == {"Limit": {"required": True, "schema": {"type": "integer"}}}


async def test_schemas(load_spec: SpecLoader) -> None:
    components = Components(schemas={"Color": {"enum": ["red"], "default": None}})
    spec = await load_spec(web.get("/", make_handler()), components=components)

    assert set(spec["components"]["schemas"]) == {"Simple", "Color"}
    assert spec["components"]["schemas"]["Color"] == {"enum": ["red"], "default": None}


async def test_empty_components(load_spec: SpecLoader) -> None:
    assert "components" not in await load_spec(components=Components())


async def test_reference_in_typed_view(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.view("/{user_id}", ReferencedInvalidRequestView),
        components=Components(responses={"Invalid": Simple}),
    )

    operations = spec["paths"]["/{user_id}"]
    assert operations["get"]["responses"]["400"] == {"$ref": "#/components/responses/Invalid"}
    # the handler returns its own model with this status
    assert "content" in operations["post"]["responses"]["400"]
    # `@docs()` replaces the annotated response
    assert operations["put"]["responses"] == {
        "200": {"$ref": "#/components/responses/Invalid"},
        "400": {"$ref": "#/components/responses/Invalid"},
    }


@pytest.mark.parametrize(
    ("doc_params", "components", "error"),
    [
        (
            {"response_models": {404: Reference(ref="#/components/responses/NotFuond")}},
            Components(responses={"NotFound": Simple}),
            (
                "POST /: #/components/responses/NotFuond (expected #/components/responses/<name>). "
                "Defined in `components`: #/components/responses/NotFound"
            ),
        ),
        (
            {"response_models": {404: Reference(ref="NotFound")}},
            Components(responses={"NotFound": Simple}),
            "POST /: NotFound (expected #/components/responses/<name>)",
        ),
        (
            {"response_models": {404: Reference(ref="#/components/headers/Limit")}},
            Components(headers={"Limit": Header()}),
            "POST /: #/components/headers/Limit (expected #/components/responses/<name>)",
        ),
        (
            {"body_model": Reference(ref="#/components/requestBodies/User")},
            None,
            (
                "POST /: #/components/requestBodies/User (expected #/components/requestBodies/<name>). "
                "Defined in `components`: none"
            ),
        ),
        (
            {"parameters": [Reference(ref="#/components/parameters/Page")]},
            None,
            "POST /: #/components/parameters/Page",
        ),
        ({"query_model": ReferencedExampleParams}, None, "POST /: #/components/examples/Red"),
        (
            {},
            Components(responses={"Page": Response(headers={"X": Reference(ref="#/components/headers/X")})}),
            "#/components/responses/Page: #/components/headers/X",
        ),
        (
            {},
            Components(parameters={"Page": make_parameter(examples={"X": Reference(ref="#/components/examples/X")})}),
            "#/components/parameters/Page: #/components/examples/X",
        ),
        (
            {},
            Components(headers={"Limit": Header(examples={"X": Reference(ref="#/components/examples/X")})}),
            "#/components/headers/Limit: #/components/examples/X",
        ),
    ],
)
async def test_undefined_component(doc_params: dict[str, Any], components: Components | None, error: str) -> None:
    app = web.Application()
    app.router.add_post("/", make_handler(**doc_params))
    setup_docs(app, info=Info(title="Test", version="1"), components=components)

    with pytest.raises(ValueError, match=re.escape(error)):
        await web.AppRunner(app).setup()


async def test_reference_uri_is_allowed(load_spec: SpecLoader) -> None:
    ref = "https://example.com/shared.json#/components/responses/NotFound"
    spec = await load_spec(web.post("/", make_handler(response_models={404: Reference(ref=ref)})))

    assert spec["paths"]["/"]["post"]["responses"] == {"404": {"$ref": ref}}


async def test_schema_name_conflict() -> None:
    app = web.Application()
    app.router.add_post("/", make_handler())
    setup_docs(app, info=Info(title="Test", version="1"), components=Components(schemas={"Simple": {}}))

    with pytest.raises(ValueError, match="same names as Pydantic models: Simple"):
        await web.AppRunner(app).setup()


@pytest.mark.parametrize(
    "fields",
    [
        {"responses": {"Not found": Simple}},
        {"responses": {"NotFound": {"desc": "Typo"}}},
        {"request_bodies": {"User": {"description": "Without a model"}}},
        {"security_schemes": {}},
    ],
)
def test_invalid_components(fields: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Components(**fields)
