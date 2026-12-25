import logging
from pathlib import Path

logger = logging.getLogger()


def update_version_file(version_file_path: Path, new_version: str) -> None:
    """Update the VERSION file with the new Swagger UI version.

    Args:
        version_file_path (Path): Path to the VERSION file
        new_version (str): The new Swagger UI version

    Raises:
        ValueError: If update fails
    """
    try:
        version_file_path.write_text(new_version)
    except OSError as e:
        logger.exception("Failed to update VERSION file")
        msg = f"VERSION file update failed: {e}"
        raise ValueError(msg) from e
    else:
        logger.info("Updated VERSION file")
