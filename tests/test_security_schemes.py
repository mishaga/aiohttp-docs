from typing import Any

import pytest
from pydantic import ValidationError

from aiohttp_docs import OAuthFlows, OAuthPasswordFlow, SecurityScheme, SecuritySchemeIn, SecuritySchemeType
from tests.spec_loader import SpecLoader

OPEN_ID_URL = "https://auth/.well-known/openid-configuration"
TOKEN_URL = "https://auth/token"  # noqa: S105


@pytest.mark.parametrize(
    ("scheme", "expected"),
    [
        pytest.param(
            SecurityScheme(type=SecuritySchemeType.API_KEY, name="X-Api-Key", location=SecuritySchemeIn.HEADER),
            {"type": "apiKey", "name": "X-Api-Key", "in": "header"},
            id="apiKey",
        ),
        pytest.param(
            SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer", bearer_format="JWT"),
            {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"},
            id="http",
        ),
        pytest.param(
            SecurityScheme(type=SecuritySchemeType.MUTUAL_TLS, description="Client certificate"),
            {"type": "mutualTLS", "description": "Client certificate"},
            id="mutualTLS",
        ),
        pytest.param(
            SecurityScheme(
                type=SecuritySchemeType.OAUTH2,
                flows=OAuthFlows(password=OAuthPasswordFlow(token_url=TOKEN_URL)),
                oauth2_metadata_url="https://auth/metadata",
            ),
            {
                "type": "oauth2",
                "flows": {"password": {"tokenUrl": TOKEN_URL, "scopes": {}}},
                "oauth2MetadataUrl": "https://auth/metadata",
            },
            id="oauth2",
        ),
        pytest.param(
            SecurityScheme(type=SecuritySchemeType.OPEN_ID_CONNECT, open_id_connect_url=OPEN_ID_URL),
            {"type": "openIdConnect", "openIdConnectUrl": OPEN_ID_URL},
            id="openIdConnect",
        ),
    ],
)
async def test_scheme(load_spec: SpecLoader, scheme: SecurityScheme, expected: dict[str, Any]) -> None:
    spec = await load_spec(security_schemes={"Scheme": scheme}, security=[{"Scheme": []}])

    assert spec["components"] == {"securitySchemes": {"Scheme": expected}}
    assert spec["security"] == [{"Scheme": []}]


@pytest.mark.parametrize(
    ("fields", "missing"),
    [
        ({"type": SecuritySchemeType.API_KEY}, "name, location"),
        ({"type": SecuritySchemeType.API_KEY, "name": "X-Api-Key"}, "location"),
        ({"type": SecuritySchemeType.HTTP}, "scheme"),
        ({"type": SecuritySchemeType.OAUTH2}, "flows"),
        ({"type": SecuritySchemeType.OPEN_ID_CONNECT}, "open_id_connect_url"),
    ],
)
def test_required_fields(fields: dict[str, Any], missing: str) -> None:
    with pytest.raises(ValidationError, match=rf"type `{fields['type']}` requires: {missing} \["):
        SecurityScheme(**fields)
