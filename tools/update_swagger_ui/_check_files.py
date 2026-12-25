import logging
import re
from pathlib import Path

from ._constants import INDEX_FILE_NAME, LICENSE_FILE_NAMES, STATIC_FILE_PATTERN

logger = logging.getLogger()


def check_files(directory: Path) -> None:
    """Check that a directory has all the files which the page refers to, and the files of the licence.

    Args:
        directory (Path): Directory with the new files of Swagger UI

    Raises:
        ValueError: If a file is missing, such a directory must not replace the old one
    """
    try:
        _check_files(directory)
    except OSError as e:
        logger.exception("Failed to check files in %s", directory)
        msg = f"Check of files failed: {e}"
        raise ValueError(msg) from e
    else:
        logger.info("All files of the page and of the licence are in place")


def _check_files(directory: Path) -> None:
    index = (directory / INDEX_FILE_NAME).read_text()
    names = set(re.findall(STATIC_FILE_PATTERN, index))

    if not names:
        msg = f"{INDEX_FILE_NAME} doesn't refer to any file"
        raise ValueError(msg)

    missing = sorted(name for name in names if not (directory / name).is_file())

    if missing:
        msg = f"{INDEX_FILE_NAME} refers to files which are not in the package: {', '.join(missing)}"
        raise ValueError(msg)

    missing_license_files = [name for name in LICENSE_FILE_NAMES if not (directory / name).is_file()]

    if missing_license_files:
        msg = f"Files of the licence are not in the package: {', '.join(missing_license_files)}"
        raise ValueError(msg)
