from aiohttp import web

from tests import models, other_models
from tests.handlers import make_handler
from tests.spec_loader import SpecLoader

REF = "#/components/schemas/"


def get_response_ref(spec: dict, path: str) -> str:
    return spec["paths"][path]["get"]["responses"]["200"]["content"]["application/json"]["schema"]["$ref"]


async def test_recursive_model(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", make_handler(response_models={200: models.Node})))

    node = spec["components"]["schemas"]["Node"]
    assert node["type"] == "object"
    assert node["properties"]["children"]["items"] == {"$ref": f"{REF}Node"}


async def test_different_models_with_same_name(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.get("/one", make_handler(response_models={200: models.Simple})),
        web.get("/two", make_handler(response_models={200: other_models.Simple})),
    )

    schemas = spec["components"]["schemas"]
    one = schemas[get_response_ref(spec, "/one").removeprefix(REF)]
    two = schemas[get_response_ref(spec, "/two").removeprefix(REF)]
    assert set(one["properties"]) == {"id"}
    assert set(two["properties"]) == {"title"}


async def test_generic_model_has_valid_component_name(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", make_handler(response_models={200: models.Page[models.Simple]})))

    assert set(spec["components"]["schemas"]) == {"Page_Simple_", "Simple"}
    assert get_response_ref(spec, "/") == f"{REF}Page_Simple_"


async def test_discriminator_mapping_points_to_components(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.get("/", make_handler(response_models={200: models.Owner})))

    pet = spec["components"]["schemas"]["Owner"]["properties"]["pet"]
    assert pet["discriminator"]["mapping"] == {"cat": f"{REF}Cat", "dog": f"{REF}Dog"}


async def test_body_and_response_versions_of_one_model(load_spec: SpecLoader) -> None:
    model = models.WithComputedField
    spec = await load_spec(web.post("/", make_handler(body_model=model, response_models={200: model})))

    operation = spec["paths"]["/"]["post"]
    schemas = spec["components"]["schemas"]
    body_ref = operation["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    response_ref = operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"]
    assert set(schemas[body_ref.removeprefix(REF)]["properties"]) == {"first", "nickname"}
    assert set(schemas[response_ref.removeprefix(REF)]["properties"]) == {"first", "nickname", "full"}


async def test_null_default_is_omitted(load_spec: SpecLoader) -> None:
    model = models.WithDefaults
    spec = await load_spec(web.post("/", make_handler(body_model=model, response_models={200: model})))

    schemas = spec["components"]["schemas"]
    assert set(schemas) == {"Simple", "WithDefaults"}
    assert "required" not in schemas["WithDefaults"]
    assert schemas["WithDefaults"]["properties"] == {
        "name": {"anyOf": [{"type": "string"}, {"type": "null"}], "title": "Name"},
        "simple": {"anyOf": [{"$ref": f"{REF}Simple"}, {"type": "null"}]},
        "explicit": {"anyOf": [{"type": "string"}, {"type": "null"}], "title": "Explicit", "default": None},
        "count": {"type": "integer", "title": "Count", "default": 0},
        "is_active": {"type": "boolean", "title": "Is Active", "default": False},
        "text": {"type": "string", "title": "Text", "default": ""},
    }
