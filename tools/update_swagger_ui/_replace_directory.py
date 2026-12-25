import logging
import shutil
from pathlib import Path

logger = logging.getLogger()


def replace_directory(*, source: Path, target: Path, backup: Path) -> None:
    """Put a new directory in place of the old one, the old one comes back if it fails.

    Args:
        source (Path): The new directory, it is moved
        target (Path): The directory to replace
        backup (Path): Where the old directory is kept while it is being replaced

    Raises:
        ValueError: If the replacement fails
    """
    try:
        _replace_directory(source=source, target=target, backup=backup)
    except OSError as e:
        logger.exception("Failed to replace directory %s", target)
        msg = f"Directory replacement failed: {e}"
        raise ValueError(msg) from e
    else:
        logger.info("Directory %s is replaced", target)


def _replace_directory(*, source: Path, target: Path, backup: Path) -> None:
    if target.exists():
        shutil.move(target, backup)

    try:
        shutil.move(source, target)
    except BaseException:
        # whatever has happened, an interruption included, the old files must not be lost
        shutil.rmtree(target, ignore_errors=True)
        if backup.exists():
            shutil.move(backup, target)
        raise
