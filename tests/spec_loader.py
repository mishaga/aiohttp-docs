from typing import Any

from aiohttp import web
from pytest_aiohttp.plugin import AiohttpClient

from aiohttp_docs import Info, setup_docs


class SpecLoader:
    def __init__(self, aiohttp_client: AiohttpClient) -> None:
        self._aiohttp_client = aiohttp_client

    async def __call__(self, *routes: web.AbstractRouteDef, **setup_params: Any) -> dict[str, Any]:  # noqa: ANN401
        app = web.Application()
        app.add_routes(routes)
        setup_docs(app, **{"info": Info(title="Test", version="1"), **setup_params})
        client = await self._aiohttp_client(app)

        response = await client.get("/api/openapi.json")
        assert response.status == 200
        assert response.content_type == "application/json"
        return await response.json()
