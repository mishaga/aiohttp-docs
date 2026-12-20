import importlib
import sys

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, make_mocked_request
from aiohttp_di import MissingDependencyError, provide, validate_views
from pytest_aiohttp.plugin import AiohttpClient

from aiohttp_docs import TypedView
from aiohttp_docs.di import InjectableTypedView
from tests.injectable_typed_views import Greeter, GreetingView
from tests.spec_loader import SpecLoader


@pytest.fixture
async def client(aiohttp_client: AiohttpClient) -> TestClient:
    app = web.Application()
    app.router.add_view("/greetings/{name}", GreetingView)
    provide(app, Greeter, factory=Greeter)
    validate_views(app)
    return await aiohttp_client(app)


def test_is_typed_view() -> None:
    assert issubclass(InjectableTypedView, TypedView)


async def test_dependency_is_injected(client: TestClient) -> None:
    response = await client.get("/greetings/John")

    assert response.status == 200
    assert await response.json() == {"text": "Hello, John!"}


async def test_method_not_allowed(client: TestClient) -> None:
    assert (await client.post("/greetings/John")).status == 405


async def test_explicit_dependency() -> None:
    request = make_mocked_request("GET", "/greetings/John", match_info={"name": "John"})

    response = await GreetingView(request, greeter=Greeter("Hi"))

    assert isinstance(response, web.Response)
    assert response.text == '{"text":"Hi, John!"}'


def test_missing_dependency() -> None:
    app = web.Application()
    app.router.add_view("/greetings/{name}", GreetingView)

    with pytest.raises(MissingDependencyError):
        validate_views(app)


async def test_documentation(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.view("/greetings/{name}", GreetingView))
    operation = spec["paths"]["/greetings/{name}"]["get"]

    assert [parameter["name"] for parameter in operation["parameters"]] == ["name"]
    assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/Greeting"
    }
    assert "400" in operation["responses"]


def test_aiohttp_di_is_not_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in [name for name in sys.modules if name.startswith("aiohttp_docs.di")]:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.setitem(sys.modules, "aiohttp_di", None)

    with pytest.raises(ModuleNotFoundError, match=r"pip install aiohttp-docs\[di\]") as e:
        importlib.import_module("aiohttp_docs.di")

    assert e.value.name == "aiohttp_di"
