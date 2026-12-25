import re

import pytest
from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import (
    ApiEndpoint,
    Info,
    Reference,
    Response,
    SecurityRequirement,
    SecurityScheme,
    SecuritySchemeType,
    docs,
    setup_docs,
)
from aiohttp_docs._parameter_helpers import get_parameter_examples
from tests.handlers import SimpleView, make_handler
from tests.models import Simple
from tests.spec_loader import SpecLoader

SCHEMES = {"Bearer": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer")}


def make_app(
    *,
    endpoint: list[SecurityRequirement] | None = None,
    security: list[SecurityRequirement] | None = None,
    schemes: dict[str, SecurityScheme] | None = None,
) -> web.Application:
    app = web.Application()
    app.router.add_post("/users", make_handler(security=endpoint or []))
    setup_docs(app, info=Info(title="Test", version="1"), security_schemes=schemes, security=security)
    return app


def test_unknown_model_field() -> None:
    with pytest.raises(ValidationError, match="license"):
        Info(title="Test", version="1", license="MIT")


def test_unknown_docs_field() -> None:
    with pytest.raises(TypeError, match=re.escape("docs() got unknown fields: sumary.")):
        docs(sumary="Typo", response_models={200: Simple})


def test_unknown_response_field() -> None:
    with pytest.raises(TypeError, match="Response for status 404 got unknown fields: desc"):
        docs(response_models={200: Simple, 404: Response(desc="Typo")})


@pytest.mark.parametrize(
    ("params", "message"),
    [
        ({"tags": "Users"}, "`tags` of docs() must be a list, not 'Users'"),
        ({"security": {"Bearer": []}}, "`security` of docs() must be a list, not {'Bearer': []}"),
        ({"parameters": Reference(ref="#/components/parameters/Id")}, "`parameters` of docs() must be a list, not "),
        ({"response_models": Simple}, "`response_models` of docs() must be a dict, not "),
        ({"callbacks": [Reference(ref="#/components/callbacks/Done")]}, "`callbacks` of docs() must be a dict, not "),
    ],
)
def test_one_value_instead_of_many(params: ApiEndpoint, message: str) -> None:
    with pytest.raises(TypeError, match=re.escape(message)):
        docs(**params)


def test_values_which_are_not_set() -> None:
    docs(tags=None, security=None, response_models={200: Simple})


def test_decorated_class() -> None:
    with pytest.raises(TypeError, match=r"decorate methods of SimpleView instead of the class"):
        docs(tags=["Users"])(SimpleView)


async def test_undefined_endpoint_scheme() -> None:
    app = make_app(endpoint=[{"Bearer": []}, {"Baerer": []}], schemes=SCHEMES)

    with pytest.raises(ValueError, match=r"POST /users: Baerer\. Defined in `security_schemes`: Bearer"):
        await web.AppRunner(app).setup()


async def test_undefined_global_scheme() -> None:
    app = make_app(security=[{"Bearer": []}])

    with pytest.raises(ValueError, match=r"setup_docs\(\): Bearer\. Defined in `security_schemes`: none"):
        await web.AppRunner(app).setup()


async def test_scheme_uri_is_allowed(load_spec: SpecLoader) -> None:
    security = [{"https://example.com/shared.json#/components/securitySchemes/Bearer": []}]
    spec = await load_spec(security=security)

    assert spec["security"] == security


def test_dict_examples() -> None:
    examples = get_parameter_examples([{"summary": "Named", "value": 1}, {"id": 1}])

    assert [example.value for example in examples.values()] == [1, {"id": 1}]
    assert list(examples) == ["Named", "{'id': 1}"]


def test_dict_example_without_value_is_a_value() -> None:
    raw_examples = [{"summary": 5}, {"description": "text"}, {}]
    examples = get_parameter_examples(raw_examples)

    assert [example.value for example in examples.values()] == raw_examples


@pytest.mark.parametrize(
    ("params", "source"),
    [
        ({"response_models": {200: list[Simple]}}, "Response for status 200"),
        ({"response_models": {200: int}}, "Response for status 200"),
        ({"response_models": {200: Response(model=list[Simple])}}, "Response for status 200: `model`"),
        ({"body_model": list[Simple]}, "`body_model` of docs()"),
        ({"query_model": dict}, "`query_model` of docs()"),
    ],
)
def test_not_a_model(params: ApiEndpoint, source: str) -> None:
    with pytest.raises(TypeError, match=re.escape(f"{source} must be a Pydantic model, not ")):
        docs(**params)
