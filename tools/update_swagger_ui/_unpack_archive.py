import logging
import tarfile
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath

from ._constants import ARCHIVE_ROOT_DIR, SKIPPED_FILE_PATTERNS

logger = logging.getLogger()


def unpack_archive(tar_path: Path, target_dir: Path) -> None:
    """Unpack files of Swagger UI from an archive of the package to a directory.

    Args:
        tar_path (Path): Path to the tar file
        target_dir (Path): Directory to extract to

    Raises:
        ValueError: If extraction fails
    """
    logger.info("Unpacking archive %s", tar_path)

    try:
        _unpack_archive(tar_path, target_dir)
    except (OSError, tarfile.TarError) as e:
        logger.exception("Failed to extract %s", tar_path)
        msg = f"Extraction failed: {e}"
        raise ValueError(msg) from e
    else:
        logger.info("Archive unpacked to %s", target_dir)


def _unpack_archive(tar_path: Path, target_dir: Path) -> None:
    prefix = f"{ARCHIVE_ROOT_DIR}/"

    with tarfile.open(tar_path) as tar_file:
        members = []
        for member in tar_file.getmembers():
            if member.isfile() and member.name.startswith(prefix) and not _is_skipped(member.name):
                member.name = member.name.removeprefix(prefix)
                members.append(member)

        tar_file.extractall(
            path=target_dir,
            members=members,
            filter="data",
        )


def _is_skipped(name: str) -> bool:
    file_name = PurePosixPath(name).name
    return any(fnmatchcase(file_name, pattern) for pattern in SKIPPED_FILE_PATTERNS)
