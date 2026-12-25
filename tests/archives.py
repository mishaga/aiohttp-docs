import base64
import hashlib
import io
import tarfile
from pathlib import Path


def make_archive(path: Path, files: dict[str, bytes]) -> Path:
    """Create an archive with the files, like the one of a package in the npm registry."""
    with tarfile.open(path, "w:gz") as tar_file:
        for name, content in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(content)
            tar_file.addfile(info, io.BytesIO(content))

    return path


def get_integrity(path: Path) -> str:
    """Return the checksum of the file in the format of the npm registry."""
    digest = hashlib.sha512(path.read_bytes()).digest()
    return f"sha512-{base64.b64encode(digest).decode()}"


def get_file_names(directory: Path) -> list[str]:
    """Return names of all files of the directory."""
    return sorted(path.name for path in directory.iterdir())
