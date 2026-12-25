from pathlib import Path
from typing import Final

from aiohttp import ClientTimeout

CURRENT_DIR: Final[Path] = Path(__file__).resolve().parent
PROJECT_DIR: Final[Path] = CURRENT_DIR.parent.parent
README_PATH: Final[Path] = PROJECT_DIR / "README.md"

SWAGGER_UI_REPO_NAME: Final[str] = "swagger-api/swagger-ui"
SWAGGER_UI_REPO_URL: Final[str] = f"https://github.com/{SWAGGER_UI_REPO_NAME}"
SWAGGER_UI_RELEASE_URL_TEMPLATE: Final[str] = f"{SWAGGER_UI_REPO_URL}/releases/tag/{{version}}"

# The files are taken from the package in the npm registry: a published version of it can't be changed,
# and the registry has its checksum. An archive of the repository is built by GitHub on request and has no checksum
NPM_REGISTRY_URL: Final[str] = "https://registry.npmjs.org"
SWAGGER_UI_PACKAGE_NAME: Final[str] = "swagger-ui-dist"
SWAGGER_UI_LATEST_PACKAGE_URL: Final[str] = f"{NPM_REGISTRY_URL}/{SWAGGER_UI_PACKAGE_NAME}/latest"
SWAGGER_UI_ARCHIVE_URL_TEMPLATE: Final[str] = (
    f"{NPM_REGISTRY_URL}/{SWAGGER_UI_PACKAGE_NAME}/-/{SWAGGER_UI_PACKAGE_NAME}-{{version}}.tgz"
)

# A version becomes a part of URLs and of the README, so nothing but numbers is accepted: `5.36.0`
PACKAGE_VERSION_PATTERN: Final[str] = r"\d+\.\d+\.\d+"

# The checksum in the registry is the name of the algorithm and the digest in Base64: `sha512-...`
INTEGRITY_ALGORITHM: Final[str] = "sha512"

# All files of the package are in this directory of its archive
ARCHIVE_ROOT_DIR: Final[str] = "package"

# Files of the package which the page doesn't need: source maps, logs of the build and the files for Node.js
SKIPPED_FILE_PATTERNS: Final[tuple[str, ...]] = (
    "*.map",
    "log.*.txt",
    "package.json",
    "index.js",
    "absolute-path.js",
    "README.md",
)

# Swagger UI is distributed under the Apache License 2.0, which requires its copy and the notice to go with the files
LICENSE_FILE_NAMES: Final[tuple[str, ...]] = ("LICENSE", "NOTICE")

INDEX_FILE_NAME: Final[str] = "index.html"

# A file which the page refers to: `$static/swagger-ui.css`
STATIC_FILE_PATTERN: Final[str] = r"\$static/([\w.-]+)"

NPM_REGISTRY_REQUEST_TIMEOUT: Final[ClientTimeout] = ClientTimeout(total=10)  # seconds
NPM_REGISTRY_DOWNLOAD_FILE_TIMEOUT: Final[ClientTimeout] = ClientTimeout(total=30)  # seconds
