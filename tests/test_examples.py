from pathlib import Path
from typing import Any

import pytest

import examples
from aiohttp_docs._constants import ROUTE_NAME_SPEC_VIEW, ROUTE_NAME_SWAGGER_VIEW
from aiohttp_docs._schema_helpers import find_schema_names
from tests.example_loader import ExampleLoader
from tests.example_requests import EXAMPLE_REQUESTS

EXAMPLES = sorted(path.parent.name for path in Path(examples.__path__[0]).glob("*/__main__.py"))


@pytest.mark.parametrize("name", EXAMPLES)
async def test_docs(load_example: ExampleLoader, name: str) -> None:
    client = await load_example(name)
    router = client.app.router

    assert (await client.get(router[ROUTE_NAME_SWAGGER_VIEW].url_for())).status == 200

    response = await client.get(router[ROUTE_NAME_SPEC_VIEW].url_for())
    assert response.status == 200
    spec = await response.json()
    assert spec["paths"]
    assert set(find_schema_names(spec)) <= set(spec["components"]["schemas"])


@pytest.mark.filterwarnings("ignore:Use :DeprecationWarning")  # deprecated handlers are a part of the examples
@pytest.mark.parametrize(("name", "method", "url", "params", "status"), EXAMPLE_REQUESTS)
async def test_request(  # noqa: PLR0913
    load_example: ExampleLoader,
    *,
    name: str,
    method: str,
    url: str,
    params: dict[str, Any],
    status: int,
) -> None:
    client = await load_example(name)

    response = await client.request(method, url, **params)

    assert response.status == status, await response.text()


def test_every_example_has_requests() -> None:
    assert {name for name, *_ in EXAMPLE_REQUESTS} == set(EXAMPLES)


@pytest.mark.parametrize(
    ("name", "url"),
    [
        ("docs_settings", "/docs"),
        ("comprehensive", "/api/docs"),
        ("comprehensive", "/admin/api/docs"),
    ],
)
async def test_docs_are_disabled_in_production(load_example: ExampleLoader, name: str, url: str) -> None:
    client = await load_example(name, environment="PRODUCTION")

    assert (await client.get(url)).status == 404
    assert (await client.get("/ping")).status == 200
