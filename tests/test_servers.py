import pytest
from aiohttp import web
from pydantic import ValidationError

from aiohttp_docs import Server, ServerVariable
from tests.handlers import make_handler
from tests.spec_loader import SpecLoader


async def test_servers(load_spec: SpecLoader) -> None:
    spec = await load_spec(
        web.post("/", make_handler()),
        servers=[
            Server(url="/", description="Current server"),
            Server(
                url="https://{region}.example.com:{port}",
                variables={
                    "region": ServerVariable(default="eu", enum=["eu", "us"], description="Region"),
                    "port": ServerVariable(default="443"),
                },
            ),
        ],
    )

    assert spec["servers"] == [
        {"url": "/", "description": "Current server"},
        {
            "url": "https://{region}.example.com:{port}",
            "variables": {
                "region": {"enum": ["eu", "us"], "default": "eu", "description": "Region"},
                "port": {"default": "443"},
            },
        },
    ]


@pytest.mark.parametrize("servers", [None, []])
async def test_no_servers(load_spec: SpecLoader, servers: list[Server] | None) -> None:
    assert "servers" not in await load_spec(servers=servers)


def test_required_fields() -> None:
    with pytest.raises(ValidationError, match="url"):
        Server(description="Without URL")

    with pytest.raises(ValidationError, match="default"):
        ServerVariable(enum=["eu", "us"])
