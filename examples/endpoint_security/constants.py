"""Constants."""

from typing import Final

from aiohttp_docs import SecurityScheme, SecuritySchemeIn, SecuritySchemeType

SECURITY_SCHEMES: Final[dict[str, SecurityScheme]] = {
    "Bearer": SecurityScheme(type=SecuritySchemeType.HTTP, scheme="bearer"),
    "ApiKey": SecurityScheme(type=SecuritySchemeType.API_KEY, location=SecuritySchemeIn.HEADER, name="X-Api-Key"),
}
