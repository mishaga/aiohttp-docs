import pytest
from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import ExternalDocumentation
from tests.handlers import make_handler
from tests.spec_loader import SpecLoader


async def test_external_docs(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.post("/", make_handler(external_docs=ExternalDocumentation(url="https://docs/create"))),
        web.put("/", make_handler()),
        external_docs=ExternalDocumentation(url="https://docs", description="User guide"),
    )

    assert spec["externalDocs"] == {"url": "https://docs", "description": "User guide"}
    assert spec["paths"]["/"]["post"]["externalDocs"] == {"url": "https://docs/create"}
    assert "externalDocs" not in spec["paths"]["/"]["put"]


def test_url_is_required() -> None:
    with pytest.raises(ValidationError, match="url"):
        ExternalDocumentation(description="Without URL")
