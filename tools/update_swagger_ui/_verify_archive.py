import base64
import hashlib
import logging
from pathlib import Path

from ._constants import INTEGRITY_ALGORITHM

logger = logging.getLogger()


def verify_archive(archive_path: Path, *, integrity: str) -> None:
    """Check that the downloaded archive is the published one.

    Args:
        archive_path (Path): Path to the archive
        integrity (str): Checksum of the archive from the registry, e.g. `sha512-<digest in Base64>`

    Raises:
        ValueError: If the checksum of the archive is another one, or it can't be calculated
    """
    try:
        _verify_archive(archive_path, integrity=integrity)
    except OSError as e:
        logger.exception("Failed to read %s", archive_path)
        msg = f"Verification failed: {e}"
        raise ValueError(msg) from e
    else:
        logger.info("Checksum of the archive is correct")


def _verify_archive(archive_path: Path, *, integrity: str) -> None:
    algorithm, _, expected_digest = integrity.partition("-")

    if algorithm != INTEGRITY_ALGORITHM:
        msg = f"Checksum of the archive must be {INTEGRITY_ALGORITHM}, got {integrity!r}"
        raise ValueError(msg)

    with archive_path.open("rb") as archive_file:
        digest = hashlib.file_digest(archive_file, INTEGRITY_ALGORITHM).digest()

    actual_digest = base64.b64encode(digest).decode()

    if actual_digest != expected_digest:
        msg = f"Checksum of the archive is {actual_digest}, expected {expected_digest}"
        raise ValueError(msg)
