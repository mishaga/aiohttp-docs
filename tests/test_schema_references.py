import re
from typing import Any

import pytest
from aiohttp import web

from aiohttp_docs import Components, Header, Info, Parameter, ParameterType, Response, setup_docs
from tests.handlers import make_handler
from tests.models import ReferencedSchema, Simple, WithComputedField
from tests.spec_loader import SpecLoader

REF = "#/components/schemas/"
COLOR = {"$ref": f"{REF}Color"}
PARAMETER = Parameter(name="color", location=ParameterType.QUERY, required=False, schema_=COLOR)


async def test_defined_schemas(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.post(
            "/",
            make_handler(
                query_model=ReferencedSchema,
                body_model=ReferencedSchema,
                parameters=[PARAMETER],
                response_models={200: Response(model=Simple, headers={"X-Color": Header(schema_=COLOR)})},
            ),
        ),
        components=Components(
            schemas={
                "Color": {"enum": ["red"]},
                "Palette": {"type": "array", "items": COLOR},
                "SimpleId": {"$ref": f"{REF}Simple/properties/id"},
                "Tree": {"properties": {"children": {"items": {"$ref": f"{REF}Tree"}}}},
            },
            parameters={"Color": PARAMETER},
            headers={"Color": Header(schema_=COLOR)},
        ),
    )

    assert set(spec["components"]["schemas"]) == {
        "Color",
        "Palette",
        "ReferencedSchema",
        "Simple",
        "SimpleId",
        "Tree",
    }
    assert spec["components"]["schemas"]["ReferencedSchema"]["properties"]["color"]["$ref"] == COLOR["$ref"]
    assert [parameter["schema"]["$ref"] for parameter in spec["paths"]["/"]["post"]["parameters"]] == [
        COLOR["$ref"]
    ] * 2


@pytest.mark.parametrize(
    ("doc_params", "components", "source"),
    [
        pytest.param({}, Components(schemas={"Palette": {"items": COLOR}}), f"{REF}Palette", id="schema"),
        pytest.param(
            {},
            # names of properties are the same as keywords
            Components(schemas={"Palette": {"properties": {"default": COLOR, "examples": COLOR}}}),
            f"{REF}Palette",
            id="property",
        ),
        pytest.param(
            {}, Components(schemas={"Red": {"$ref": f"{REF}Color/enum/0"}}), f"{REF}Red", id="part of a schema"
        ),
        pytest.param(
            {}, Components(parameters={"Color": PARAMETER}), "#/components/parameters/Color", id="component parameter"
        ),
        pytest.param(
            {}, Components(headers={"X": Header(schema_=COLOR)}), "#/components/headers/X", id="component header"
        ),
        pytest.param(
            {},
            Components(responses={"Page": Response(headers={"X": Header(schema_=COLOR)})}),
            "#/components/responses/Page",
            id="header of a component response",
        ),
        pytest.param({"parameters": [PARAMETER]}, None, "POST /", id="parameter"),
        pytest.param({"query_model": ReferencedSchema}, None, "POST /", id="parameter model"),
        pytest.param({"body_model": ReferencedSchema}, None, f"{REF}ReferencedSchema", id="body model"),
        pytest.param(
            {"response_models": {200: Response(headers={"X": Header(schema_=COLOR)})}},
            None,
            "POST /",
            id="header of a response",
        ),
    ],
)
async def test_undefined_schema(doc_params: dict[str, Any], components: Components | None, source: str) -> None:
    app = web.Application()
    app.router.add_post("/", make_handler(**doc_params))
    setup_docs(app, info=Info(title="Test", version="1"), components=components)

    error = f"Undefined components: {source}: {REF}Color (expected {REF}<name>). Defined in `components`: "
    with pytest.raises(ValueError, match=re.escape(error)):
        await web.AppRunner(app).setup()


async def test_model_with_input_and_output_schemas() -> None:
    app = web.Application()
    model = WithComputedField
    app.router.add_post("/", make_handler(body_model=model, response_models={200: model}))
    components = Components(schemas={"Users": {"items": {"$ref": f"{REF}WithComputedField"}}})
    setup_docs(app, info=Info(title="Test", version="1"), components=components)

    with pytest.raises(ValueError, match=f"{REF}WithComputedField-Input, {REF}WithComputedField-Output"):
        await web.AppRunner(app).setup()


@pytest.mark.parametrize("keyword", ["const", "default", "enum", "example", "examples"])
async def test_data_is_not_checked(load_spec: SpecLoader, keyword: str) -> None:
    schema = {keyword: [COLOR]}
    spec = await load_spec(components=Components(schemas={"JsonSchema": schema}))

    assert spec["components"]["schemas"] == {"JsonSchema": schema}


async def test_other_documents_are_not_checked(load_spec: SpecLoader) -> None:
    schema = {"$ref": f"https://example.com/shared.json{REF}Color"}
    spec = await load_spec(components=Components(schemas={"Color": schema}))

    assert spec["components"]["schemas"] == {"Color": schema}
