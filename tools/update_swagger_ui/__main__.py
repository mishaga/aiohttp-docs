"""Script to update the Swagger UI files to the latest version.

This script:
1. Checks the current version of Swagger UI
2. Gets the latest version of the Swagger UI package and its checksum from the npm registry
3. Downloads the archive of the package and compares its checksum with the published one
4. Unpacks and prepares the new files in a temporary directory
5. Replaces the UI files in the project, only if all the previous steps succeeded
6. Updates version information in the README and VERSION file
"""

import asyncio
import logging
import sys
import tempfile
from pathlib import Path

from aiohttp_docs._constants import SWAGGER_UI_DIR_PATH, SWAGGER_UI_VERSION_FILE_PATH

from ._check_files import check_files
from ._constants import INDEX_FILE_NAME, SWAGGER_UI_ARCHIVE_URL_TEMPLATE
from ._download_archive import download_archive
from ._get_current_swagger_version import get_current_swagger_version
from ._get_latest_package import get_latest_package
from ._package import SwaggerUiPackage
from ._replace_directory import replace_directory
from ._unpack_archive import unpack_archive
from ._update_index_file import update_index_file
from ._update_readme_file import update_readme_file
from ._update_version_file import update_version_file
from ._verify_archive import verify_archive

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger()


async def download_and_update_swagger_ui(
    *,
    current_version: str,
    package: SwaggerUiPackage,
) -> None:
    """Download and update Swagger UI files to the specified version.

    The new files are prepared in a temporary directory, the files of the project are not touched until they are ready.

    Args:
        current_version (str): The current version of Swagger UI stored in the `aiohttp_docs/swagger` directory
        package (SwaggerUiPackage): The version to update to

    Raises:
        ValueError: If download or update fails
    """
    logger.info("Updating Swagger UI from %s to %s", current_version, package.tag)

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        tar_path = temp_path / f"{package.version}.tgz"
        new_dir_path = temp_path / "new"

        # download archive
        await download_archive(
            url=SWAGGER_UI_ARCHIVE_URL_TEMPLATE.format(version=package.version),
            target_path=tar_path,
        )

        # nothing is unpacked from an archive which is not the published one
        verify_archive(
            tar_path,
            integrity=package.integrity,
        )

        # extract archive
        unpack_archive(
            tar_path=tar_path,
            target_dir=new_dir_path,
        )

        # update index.html and the version, check the result
        update_index_file(new_dir_path / INDEX_FILE_NAME)
        update_version_file(new_dir_path / SWAGGER_UI_VERSION_FILE_PATH.name, package.tag)
        check_files(new_dir_path)

        # replace the files of the project
        replace_directory(
            source=new_dir_path,
            target=SWAGGER_UI_DIR_PATH,
            backup=temp_path / "old",
        )

    # update version references
    update_readme_file(package.tag)

    logger.info("Successfully updated Swagger UI to version %s", package.tag)


async def run() -> None:
    """Compare current and published versions of Swagger UI, update if needed."""
    # Get current and latest versions
    current_version = get_current_swagger_version()
    package = await get_latest_package()

    # Check if update is needed
    if current_version == package.tag:
        logger.info("Swagger UI is already up to date (%s)", package.tag)
        return

    # Download and update swagger UI
    await download_and_update_swagger_ui(
        current_version=current_version,
        package=package,
    )


def main() -> int:
    """Main function to update Swagger UI.

    Returns:
        int: Exit code (0 for success, 1 for error)
    """
    try:
        asyncio.run(run())
    except Exception:
        logger.exception("Failed to update Swagger UI")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
