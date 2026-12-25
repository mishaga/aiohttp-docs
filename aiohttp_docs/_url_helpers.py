def get_relative_url(path: str, /, *, page_path: str) -> str:
    """Return a reference to the path, which is relative to the page.

    A browser resolves it against the address of the page. So if a reverse proxy adds a prefix to paths of the app,
    the reference leads to the path with the prefix as well, and an absolute path would lose it.
    The reference starts with `./` or `../`, otherwise a colon in its first part would be read as a scheme of a URL.
    """
    page_dir = page_path.split("/")[:-1]
    *path_dir, name = path.split("/")

    common = 0
    for page_part, path_part in zip(page_dir, path_dir, strict=False):
        if page_part != path_part:
            break
        common += 1

    steps_up = [".."] * (len(page_dir) - common) or ["."]

    return "/".join([*steps_up, *path_dir[common:], name])
