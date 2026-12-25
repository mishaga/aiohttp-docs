from pathlib import Path

import pytest

from aiohttp_docs._constants import SWAGGER_UI_DIR_PATH
from tests.archives import get_file_names, get_integrity, make_archive
from tools.update_swagger_ui._check_files import check_files
from tools.update_swagger_ui._replace_directory import replace_directory
from tools.update_swagger_ui._unpack_archive import unpack_archive
from tools.update_swagger_ui._update_index_file import INDEX_JAVASCRIPT, update_index_file
from tools.update_swagger_ui._verify_archive import verify_archive

PAGE = """
<link rel="stylesheet" type="text/css" href="./swagger-ui.css" />
<script src="./swagger-ui-bundle.js" charset="UTF-8"> </script>
<script src="./swagger-initializer.js" charset="UTF-8"> </script>
"""


def test_verify_archive(tmp_path: Path) -> None:
    archive = make_archive(tmp_path / "package.tgz", {"package/index.html": b"page"})

    verify_archive(archive, integrity=get_integrity(archive))


def test_verify_changed_archive(tmp_path: Path) -> None:
    archive = make_archive(tmp_path / "package.tgz", {"package/index.html": b"page"})
    integrity = get_integrity(archive)
    make_archive(archive, {"package/index.html": b"another page"})

    with pytest.raises(ValueError, match="Checksum of the archive is"):
        verify_archive(archive, integrity=integrity)


@pytest.mark.parametrize(
    "integrity", ["", "sha512", "sha1-2jmj7l5rSw0yVb/vlWAYkK/YBwk=", "md5-1B2M2Y8AsgTpgAmY7PhCfg=="]
)
def test_verify_archive_with_unexpected_checksum(tmp_path: Path, integrity: str) -> None:
    archive = make_archive(tmp_path / "package.tgz", {})

    with pytest.raises(ValueError, match="Checksum of the archive"):
        verify_archive(archive, integrity=integrity)


def test_verify_missing_archive(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Verification failed"):
        verify_archive(tmp_path / "package.tgz", integrity="sha512-")


def test_unpack_archive(tmp_path: Path) -> None:
    archive = make_archive(
        tmp_path / "package.tgz",
        {
            "package/index.html": b"page",
            "package/swagger-ui.css": b"styles",
            "package/swagger-ui-bundle.js.LICENSE.txt": b"licences",
            "package/LICENSE": b"licence",
            "package/NOTICE": b"notice",
            "package/swagger-ui.css.map": b"source map",
            "package/log.bundle-sizes.swagger-ui.txt": b"log",
            "package/package.json": b"{}",
            "package/index.js": b"for Node.js",
            "package/README.md": b"readme",
            "outside/swagger-ui.js": b"not a file of the package",
        },
    )

    unpack_archive(archive, tmp_path / "new")

    assert get_file_names(tmp_path / "new") == [
        "LICENSE",
        "NOTICE",
        "index.html",
        "swagger-ui-bundle.js.LICENSE.txt",
        "swagger-ui.css",
    ]
    assert (tmp_path / "new" / "index.html").read_text() == "page"


def test_unpack_broken_archive(tmp_path: Path) -> None:
    archive = tmp_path / "package.tgz"
    archive.write_text("not an archive")

    with pytest.raises(ValueError, match="Extraction failed"):
        unpack_archive(archive, tmp_path / "new")

    assert not (tmp_path / "new").exists()


def test_update_index_file(tmp_path: Path) -> None:
    index = tmp_path / "index.html"
    index.write_text(PAGE)

    update_index_file(index)

    page = index.read_text()
    assert 'href="$static/swagger-ui.css"' in page
    assert 'src="$static/swagger-ui-bundle.js"' in page
    assert f"<script>{INDEX_JAVASCRIPT}</script>" in page
    assert "swagger-initializer.js" not in page


def test_update_unexpected_index_file(tmp_path: Path) -> None:
    index = tmp_path / "index.html"
    index.write_text('<script src="./another-script.js"></script>')

    with pytest.raises(ValueError, match="unexpected structure"):
        update_index_file(index)

    assert index.read_text() == '<script src="./another-script.js"></script>'


def test_check_files(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text('href="$static/swagger-ui.css" src="$static/swagger-ui-bundle.js"')
    (tmp_path / "swagger-ui.css").touch()

    with pytest.raises(ValueError, match=r"are not in the package: swagger-ui-bundle\.js"):
        check_files(tmp_path)

    (tmp_path / "swagger-ui-bundle.js").touch()

    with pytest.raises(ValueError, match="Files of the licence are not in the package: LICENSE, NOTICE"):
        check_files(tmp_path)

    (tmp_path / "LICENSE").touch()

    with pytest.raises(ValueError, match="Files of the licence are not in the package: NOTICE"):
        check_files(tmp_path)

    (tmp_path / "NOTICE").touch()

    check_files(tmp_path)


def test_check_bundled_files() -> None:
    check_files(SWAGGER_UI_DIR_PATH)


@pytest.mark.parametrize("page", [None, "", 'href="./swagger-ui.css"'])
def test_check_files_without_page(tmp_path: Path, page: str | None) -> None:
    if page is not None:
        (tmp_path / "index.html").write_text(page)

    with pytest.raises(ValueError, match=r"index\.html"):
        check_files(tmp_path)


def test_replace_directory(tmp_path: Path) -> None:
    source, target, backup = tmp_path / "new", tmp_path / "swagger", tmp_path / "old"
    source.mkdir()
    target.mkdir()
    (source / "new.js").touch()
    (target / "old.js").touch()

    replace_directory(source=source, target=target, backup=backup)

    assert get_file_names(target) == ["new.js"]
    assert not source.exists()


def test_replace_missing_directory(tmp_path: Path) -> None:
    source, target, backup = tmp_path / "new", tmp_path / "swagger", tmp_path / "old"
    source.mkdir()
    (source / "new.js").touch()

    replace_directory(source=source, target=target, backup=backup)

    assert get_file_names(target) == ["new.js"]


def test_failed_replacement_keeps_old_files(tmp_path: Path) -> None:
    source, target, backup = tmp_path / "new", tmp_path / "swagger", tmp_path / "old"
    target.mkdir()
    (target / "old.js").touch()

    with pytest.raises(ValueError, match="Directory replacement failed"):
        replace_directory(source=source, target=target, backup=backup)

    assert get_file_names(target) == ["old.js"]
