"""Constants."""

from typing import Final

from aiohttp_docs import SecurityScheme, SecuritySchemeIn, SecuritySchemeType

SECURITY_SCHEMES: Final[dict[str, SecurityScheme]] = {
    "Basic": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="basic", description="Login and password"),
    "Bearer": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer", bearer_format="JWT"),
    "ApiKeyHeader": SecurityScheme(
        type=SecuritySchemeType.API_KEY,
        location=SecuritySchemeIn.HEADER,
        name="X-Api-Key",
    ),
    "ApiKeyQuery": SecurityScheme(
        type=SecuritySchemeType.API_KEY,
        location=SecuritySchemeIn.QUERY,
        name="api_key",
    ),
    "ApiKeyCookie": SecurityScheme(
        type=SecuritySchemeType.API_KEY,
        location=SecuritySchemeIn.COOKIE,
        name="session_id",
    ),
    "MutualTLS": SecurityScheme(type=SecuritySchemeType.MUTUAL_TLS, description="Client certificate"),
    "OpenID": SecurityScheme(
        type=SecuritySchemeType.OPEN_ID_CONNECT,
        open_id_connect_url="https://auth.example.com/.well-known/openid-configuration",
    ),
}
