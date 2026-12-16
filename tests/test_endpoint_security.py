import pytest
from aiohttp import web

from aiohttp_docs import SecurityRequirement, SecurityScheme, SecuritySchemeType
from tests.handlers import make_handler
from tests.spec_loader import SpecLoader

SCHEMES = {
    "Bearer": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer"),
    "Basic": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="basic"),
}


@pytest.mark.parametrize(
    "security",
    [
        pytest.param([], id="public"),
        pytest.param([{"Basic": []}], id="another scheme"),
        pytest.param([{"Basic": [], "Bearer": []}], id="all schemes"),
        pytest.param([{}, {"Bearer": []}], id="optional"),
    ],
)
async def test_endpoint_overrides_global_security(load_spec: SpecLoader, security: list[SecurityRequirement]) -> None:
    spec = await load_spec(
        web.post("/", make_handler(security=security)),
        security_schemes=SCHEMES,
        security=[{"Bearer": []}],
    )

    assert spec["security"] == [{"Bearer": []}]
    assert spec["paths"]["/"]["post"]["security"] == security


async def test_endpoint_inherits_global_security(load_spec: SpecLoader) -> None:
    spec = await load_spec(web.post("/", make_handler()), security_schemes=SCHEMES, security=[{"Bearer": []}])

    assert "security" not in spec["paths"]["/"]["post"]
