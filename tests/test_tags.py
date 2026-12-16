import pytest
from aiohttp import web

from aiohttp_docs import ExternalDocumentation, Info, Tag, setup_docs
from tests.handlers import make_handler
from tests.spec_loader import SpecLoader


async def test_tags(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.post("/", make_handler(tags=["Orders", "Not described"])),
        tags=[
            Tag(name="Shop"),
            Tag(
                name="Orders",
                summary="Orders of users",
                description="**Markdown**",
                external_docs=ExternalDocumentation(url="https://docs/orders"),
                parent="Shop",
                kind="nav",
            ),
        ],
    )

    assert spec["tags"] == [
        {"name": "Shop"},
        {
            "name": "Orders",
            "summary": "Orders of users",
            "description": "**Markdown**",
            "externalDocs": {"url": "https://docs/orders"},
            "parent": "Shop",
            "kind": "nav",
        },
    ]
    assert spec["paths"]["/"]["post"]["tags"] == ["Orders", "Not described"]


@pytest.mark.parametrize("tags", [None, []])
async def test_no_tags(load_spec: SpecLoader, tags: list[Tag] | None) -> None:
    assert "tags" not in await load_spec(tags=tags)


@pytest.mark.parametrize(
    ("tags", "error"),
    [
        ([Tag(name="A"), Tag(name="B"), Tag(name="A")], "Duplicated tags: A$"),
        ([Tag(name="A", parent="B")], "Undefined parents of tags: A: B$"),
        ([Tag(name="A", parent="A")], "Tag is a parent of itself: A$"),
        ([Tag(name="A", parent="B"), Tag(name="B", parent="C"), Tag(name="C", parent="B")], "parent of itself: B$"),
    ],
)
async def test_invalid_tags(tags: list[Tag], error: str) -> None:
    app = web.Application()
    setup_docs(app, info=Info(title="Test", version="1"), tags=tags)

    with pytest.raises(ValueError, match=error):
        await web.AppRunner(app).setup()
