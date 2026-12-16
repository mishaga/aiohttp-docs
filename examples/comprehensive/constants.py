"""Constants."""

from typing import Final

from aiohttp_docs import (
    Contact,
    Info,
    Licence,
    OAuthAuthorizationCodeFlow,
    OAuthClientCredentialsFlow,
    OAuthFlows,
    SecurityRequirement,
    SecurityScheme,
    SecuritySchemeIn,
    SecuritySchemeType,
    Server,
    ServerVariable,
)

TOKEN_URL: Final[str] = "https://auth.website.com/token"  # noqa: S105

INFO: Final[Info] = Info(
    title="Example API",
    version="0.1.0",
    summary="All features of aiohttp-docs",
    description="Description with **Markdown**",
    terms_of_service="https://website.com/terms",
    contact=Contact(name="Support", url="https://website.com/support", email="support@website.com"),
    licence=Licence(name="MIT", url="https://opensource.org/license/mit"),
)

SERVERS: Final[list[Server]] = [
    Server(
        url="/",
        description="Current server",
    ),
    Server(
        url="https://api.website.com",
        description="Prod API server",
    ),
    Server(
        url="https://api-{environment}.website.com:{port}",
        description="Dev API servers",
        variables={
            "environment": ServerVariable(
                enum=["dev", "test", "stage"],
                default="dev",
                description="Name of the environment",
            ),
            "port": ServerVariable(
                default="443",
                description="Port of the server",
            ),
        },
    ),
]

SECURITY_SCHEMES: Final[dict[str, SecurityScheme]] = {
    "BearerAuth": SecurityScheme(
        type=SecuritySchemeType.HTTP,
        scheme="bearer",
        bearer_format="JWT",
    ),
    "CookieAuth": SecurityScheme(
        type=SecuritySchemeType.API_KEY,
        name="session_id",
        location=SecuritySchemeIn.COOKIE,
    ),
    "OAuth2": SecurityScheme(
        type=SecuritySchemeType.OAUTH2,
        description="For administrators",
        flows=OAuthFlows(
            authorization_code=OAuthAuthorizationCodeFlow(
                authorization_url="https://auth.website.com/authorize",
                token_url=TOKEN_URL,
                refresh_url="https://auth.website.com/refresh",
                scopes={"stats:read": "Read statistics", "cache:write": "Purge cache"},
            ),
            client_credentials=OAuthClientCredentialsFlow(
                token_url=TOKEN_URL,
                scopes={"stats:read": "Read statistics"},
            ),
        ),
    ),
    "OpenID": SecurityScheme(
        type=SecuritySchemeType.OPEN_ID_CONNECT,
        open_id_connect_url="https://auth.website.com/.well-known/openid-configuration",
    ),
    "MutualTLS": SecurityScheme(
        type=SecuritySchemeType.MUTUAL_TLS,
        description="Client certificate",
    ),
}

# Any of these schemes is enough
SECURITY: Final[list[SecurityRequirement]] = [
    {"BearerAuth": []},
    {"CookieAuth": []},
]
