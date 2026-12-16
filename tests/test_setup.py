from aiohttp import web
from pytest_aiohttp.plugin import AiohttpClient

from aiohttp_docs import Info, Licence, SecurityScheme, SecuritySchemeIn, SecuritySchemeType, setup_docs
from tests.handlers import make_handler
from tests.spec_loader import SpecLoader

INFO = Info(title="Test", version="1")


async def test_app_without_documented_routes(load_spec: SpecLoader) -> None:
    spec = await load_spec()

    assert spec == {"openapi": "3.2.0", "info": {"title": "Test", "version": "1"}, "paths": {}}


async def test_field_names_match_specification(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        info=Info(title="Test", version="1", terms_of_service="https://terms", licence=Licence(name="MIT")),
        security_schemes={
            "Cookie": SecurityScheme(
                type=SecuritySchemeType.API_KEY,
                name="session_id",
                location=SecuritySchemeIn.COOKIE,
            ),
        },
        security=[{"Cookie": []}],
    )

    assert spec["info"]["license"] == {"name": "MIT"}
    assert spec["info"]["termsOfService"] == "https://terms"
    assert spec["components"]["securitySchemes"] == {"Cookie": {"type": "apiKey", "name": "session_id", "in": "cookie"}}
    assert spec["security"] == [{"Cookie": []}]


async def test_routes_added_after_setup(aiohttp_client: AiohttpClient) -> None:
    app = web.Application()
    setup_docs(app, info=INFO)
    app.router.add_post("/late", make_handler())
    client = await aiohttp_client(app)

    spec = await (await client.get("/api/openapi.json")).json()
    assert set(spec["paths"]) == {"/late"}


async def test_docs_in_subapp(aiohttp_client: AiohttpClient) -> None:
    subapp = web.Application()
    subapp.router.add_post("/users", make_handler())
    setup_docs(subapp, info=INFO)
    app = web.Application()
    app.add_subapp("/v1", subapp)
    client = await aiohttp_client(app)

    spec = await (await client.get("/v1/api/openapi.json")).json()
    assert set(spec["paths"]) == {"/v1/users"}

    html = await (await client.get("/v1/api/docs")).text()
    assert 'url: "/v1/api/openapi.json"' in html
    assert 'src="/v1/static/swagger/swagger-ui-bundle.js"' in html
    assert (await client.get("/v1/static/swagger/swagger-ui-bundle.js")).status == 200


async def test_disabled(aiohttp_client: AiohttpClient) -> None:
    app = web.Application()
    setup_docs(app, info=INFO, enabled=False)
    client = await aiohttp_client(app)

    for url in ("/api/openapi.json", "/api/docs", "/static/swagger/index.css"):
        assert (await client.get(url)).status == 404
