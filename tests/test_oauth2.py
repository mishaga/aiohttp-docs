import pytest
from aiohttp import web
from pydantic import ValidationError
from pytest_aiohttp.plugin import AiohttpClient

from aiohttp_docs import (
    Info,
    OAuthAuthorizationCodeFlow,
    OAuthClientCredentialsFlow,
    OAuthDeviceAuthorizationFlow,
    OAuthFlows,
    OAuthImplicitFlow,
    OAuthPasswordFlow,
    SecurityScheme,
    SecuritySchemeType,
    setup_docs,
)
from tests.spec_loader import SpecLoader

AUTH_URL = "https://auth/authorize"
TOKEN_URL = "https://auth/token"  # noqa: S105
REFRESH_URL = "https://auth/refresh"
DEVICE_URL = "https://auth/device"
SCOPES = {"read": "Read access"}


async def test_all_flows(load_spec: SpecLoader) -> None:
    flows = OAuthFlows(
        implicit=OAuthImplicitFlow(authorization_url=AUTH_URL, scopes=SCOPES),
        password=OAuthPasswordFlow(token_url=TOKEN_URL, refresh_url=REFRESH_URL),
        client_credentials=OAuthClientCredentialsFlow(token_url=TOKEN_URL),
        authorization_code=OAuthAuthorizationCodeFlow(authorization_url=AUTH_URL, token_url=TOKEN_URL, scopes=SCOPES),
        device_authorization=OAuthDeviceAuthorizationFlow(device_authorization_url=DEVICE_URL, token_url=TOKEN_URL),
    )
    spec = await load_spec(
        security_schemes={"OAuth2": SecurityScheme(type=SecuritySchemeType.OAUTH2, flows=flows)},
        security=[{"OAuth2": ["read"]}],
    )

    assert spec["security"] == [{"OAuth2": ["read"]}]
    assert spec["components"]["securitySchemes"]["OAuth2"] == {
        "type": "oauth2",
        "flows": {
            "implicit": {"authorizationUrl": AUTH_URL, "scopes": SCOPES},
            "password": {"tokenUrl": TOKEN_URL, "refreshUrl": REFRESH_URL, "scopes": {}},
            "clientCredentials": {"tokenUrl": TOKEN_URL, "scopes": {}},
            "authorizationCode": {"authorizationUrl": AUTH_URL, "tokenUrl": TOKEN_URL, "scopes": SCOPES},
            "deviceAuthorization": {"deviceAuthorizationUrl": DEVICE_URL, "tokenUrl": TOKEN_URL, "scopes": {}},
        },
    }


def test_required_url_is_validated() -> None:
    with pytest.raises(ValidationError):
        OAuthAuthorizationCodeFlow(authorization_url=AUTH_URL)


async def test_redirect_page_is_served(aiohttp_client: AiohttpClient) -> None:
    app = web.Application()
    setup_docs(app, info=Info(title="Test", version="1"), static_url_path="/assets")
    client = await aiohttp_client(app)

    html = await (await client.get("/api/docs")).text()
    assert 'oauth2RedirectUrl: new URL("../assets/oauth2-redirect.html", window.location.href).href' in html
    assert (await client.get("/assets/oauth2-redirect.html")).status == 200
    assert (await client.get("/assets/oauth2-redirect.js")).status == 200
