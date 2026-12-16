import importlib

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient
from pytest_aiohttp.plugin import AiohttpClient


class ExampleLoader:
    """Runs `main()` of an example, but serves its app with a test client instead of `web.run_app()`."""

    def __init__(self, aiohttp_client: AiohttpClient, monkeypatch: pytest.MonkeyPatch) -> None:
        self._aiohttp_client = aiohttp_client
        self._monkeypatch = monkeypatch

    async def __call__(self, name: str, environment: str = "") -> TestClient:
        apps: list[web.Application] = []
        self._monkeypatch.setattr(web, "run_app", apps.append)
        self._monkeypatch.setenv("ENVIRONMENT", environment)

        importlib.import_module(f"examples.{name}.__main__").main()

        (app,) = apps
        return await self._aiohttp_client(app)
