from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import pytest
from aiohttp import web
from pytest_aiohttp.plugin import AiohttpClient

from aiohttp_docs import Info, Licence, SecurityScheme, SecuritySchemeIn, SecuritySchemeType, setup_docs
from tests.handlers import make_handler
from tests.spec_loader import SpecLoader
from tests.swagger_page import get_page_references

INFO = Info(title="Test", version="1")
PROXY_PREFIX = "/gateway/my-service"


async def test_app_without_documented_routes(load_spec: SpecLoader) -> None:
    spec = await load_spec()

    assert spec == {"openapi": "3.2.1", "info": {"title": "Test", "version": "1"}, "paths": {}}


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
    assert 'url: "./openapi.json"' in html
    assert 'src="../static/swagger/swagger-ui-bundle.js"' in html
    assert (await client.get("/v1/static/swagger/swagger-ui-bundle.js")).status == 200


@pytest.mark.parametrize(
    ("setup_params", "page_path"),
    [
        ({}, "/api/docs"),
        (
            {"spec_url_path": "/docs/openapi.json", "swagger_url_path": "/docs", "static_url_path": "/docs/static"},
            "/docs",
        ),
        (
            {"spec_url_path": "/openapi.json", "swagger_url_path": "/api/v1/docs/", "static_url_path": "/a"},
            "/api/v1/docs/",
        ),
        ({"spec_url_path": "/api/docs/", "swagger_url_path": "/"}, "/"),
        ({"spec_url_path": "/a:b/openapi.json", "swagger_url_path": "/{lang}/docs"}, "/en/docs"),
    ],
)
async def test_page_behind_reverse_proxy(
    aiohttp_client: AiohttpClient,
    setup_params: dict[str, Any],
    page_path: str,
) -> None:
    app = web.Application()
    setup_docs(app, info=INFO, **setup_params)
    client = await aiohttp_client(app)

    references = get_page_references(await (await client.get(page_path)).text())

    assert len(references) == 8
    for reference in references:
        # a browser resolves a reference against the address of the page, which has the prefix of the proxy
        public_path = urljoin(f"{PROXY_PREFIX}{page_path}", reference)
        assert public_path.startswith(f"{PROXY_PREFIX}/")
        # and the proxy removes the prefix when it passes the request on to the app
        assert (await client.get(public_path.removeprefix(PROXY_PREFIX))).status == 200


async def test_static_files_of_app(aiohttp_client: AiohttpClient, static_dir: Path) -> None:
    app = web.Application()
    app.router.add_static("/static", static_dir)
    app.router.add_get("/static/{tail:.*}", make_handler())
    setup_docs(app, info=INFO)
    client = await aiohttp_client(app)

    # routes of the app with the same beginning of the path, which were added earlier, don't hide the docs
    assert (await client.get("/static/swagger/swagger-ui.css")).status == 200
    assert await (await client.get("/static/app.css")).text() == "body {}"


async def test_disabled(aiohttp_client: AiohttpClient) -> None:
    app = web.Application()
    setup_docs(app, info=INFO, enabled=False)
    client = await aiohttp_client(app)

    for url in ("/api/openapi.json", "/api/docs", "/static/swagger/index.css"):
        assert (await client.get(url)).status == 404
