from aiohttp import web

from tests.handlers import make_handler
from tests.models import PathParams, QueryParams
from tests.spec_loader import SpecLoader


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
