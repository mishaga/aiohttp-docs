"""Constants."""

from typing import Final

from aiohttp_docs import (
    OAuthAuthorizationCodeFlow,
    OAuthClientCredentialsFlow,
    OAuthDeviceAuthorizationFlow,
    OAuthFlows,
    OAuthImplicitFlow,
    OAuthPasswordFlow,
)

# Replace it with the address of your OAuth2 provider
AUTHORIZATION_URL: Final[str] = "https://auth.example.com/authorize"
DEVICE_URL: Final[str] = "https://auth.example.com/device"
TOKEN_URL: Final[str] = "https://auth.example.com/token"  # noqa: S105
REFRESH_URL: Final[str] = "https://auth.example.com/refresh"

SCOPES: Final[dict[str, str]] = {
    "users:read": "Read users",
    "users:write": "Create users",
}

OAUTH_FLOWS: Final[OAuthFlows] = OAuthFlows(
    authorization_code=OAuthAuthorizationCodeFlow(
        authorization_url=AUTHORIZATION_URL,
        token_url=TOKEN_URL,
        refresh_url=REFRESH_URL,
        scopes=SCOPES,
    ),
    client_credentials=OAuthClientCredentialsFlow(token_url=TOKEN_URL, scopes=SCOPES),
    device_authorization=OAuthDeviceAuthorizationFlow(
        device_authorization_url=DEVICE_URL,
        token_url=TOKEN_URL,
        scopes=SCOPES,
    ),
    implicit=OAuthImplicitFlow(authorization_url=AUTHORIZATION_URL, scopes=SCOPES),
    password=OAuthPasswordFlow(token_url=TOKEN_URL, scopes=SCOPES),
)
