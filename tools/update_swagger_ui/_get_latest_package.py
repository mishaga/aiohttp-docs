import json
import logging
import re

import aiohttp

from ._constants import NPM_REGISTRY_REQUEST_TIMEOUT, PACKAGE_VERSION_PATTERN, SWAGGER_UI_LATEST_PACKAGE_URL
from ._package import SwaggerUiPackage

logger = logging.getLogger()


async def get_latest_package() -> SwaggerUiPackage:
    """Get the latest version of the package with Swagger UI and its checksum.

    Returns:
        SwaggerUiPackage: The latest version in the npm registry

    Raises:
        ValueError: If the registry doesn't answer, or its answer is not the expected one
    """
    logger.info("Checking latest version at %s", SWAGGER_UI_LATEST_PACKAGE_URL)

    try:
        package = await _get_latest_package()
    except (OSError, aiohttp.ClientError, json.JSONDecodeError, KeyError, TypeError) as e:
        logger.exception("Failed to fetch latest version")
        msg = f"Could not determine latest version: {e}"
        raise ValueError(msg) from e
    else:
        logger.info("Latest Swagger UI version: %s", package.tag)

    return package


async def _get_latest_package() -> SwaggerUiPackage:
    async with (
        aiohttp.ClientSession() as session,
        session.get(url=SWAGGER_UI_LATEST_PACKAGE_URL, timeout=NPM_REGISTRY_REQUEST_TIMEOUT) as resp,
    ):
        resp.raise_for_status()
        latest = await resp.json()

    version = latest["version"]
    integrity = latest["dist"]["integrity"]

    if not (isinstance(version, str) and re.fullmatch(PACKAGE_VERSION_PATTERN, version)):
        msg = f"Unexpected version in the answer of the npm registry: {version!r}"
        raise ValueError(msg)

    if not isinstance(integrity, str):
        msg = f"Unexpected checksum in the answer of the npm registry: {integrity!r}"
        raise TypeError(msg)

    return SwaggerUiPackage(version=version, integrity=integrity)
